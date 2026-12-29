import os
import ssl
import random
from datetime import timedelta
from uuid import UUID
from collections import Counter, defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urljoin, urlsplit, parse_qs
from pathlib import Path
import json
import re
import time

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

URL = "https://www.av.se/arbetsmiljoarbete-och-inspektioner/e-tjanster-och-blanketter/sok-utstationering/"
# AV:s server skickade endast sitt slutcertifikat i december 2026.
# Komplettera kedjan lokalt med DigiCerts publicerade mellanliggande certifikat,
# men kräv fortfarande en betrodd rot, giltig kedja och korrekt värdnamn.
AV_INTERMEDIATE = Path(__file__).with_name("certificates") / "digicert-g5-tls-rsa4096-sha384-2021-ca1.pem"


def av_ssl_context():
    context = ssl.create_default_context(cafile=requests.certs.where())
    context.load_verify_locations(cafile=str(AV_INTERMEDIATE))
    # Python 3.13+ kan annars godta en mellanliggande CA som trust anchor.
    if hasattr(ssl, "VERIFY_X509_PARTIAL_CHAIN"):
        context.verify_flags &= ~ssl.VERIFY_X509_PARTIAL_CHAIN
    return context


class AVAdapter(HTTPAdapter):
    def __init__(self, *args, **kwargs):
        self.context = av_ssl_context()
        super().__init__(*args, **kwargs)

    def init_poolmanager(self, *args, **kwargs):
        kwargs["ssl_context"] = self.context
        return super().init_poolmanager(*args, **kwargs)

    def proxy_manager_for(self, proxy, **kwargs):
        kwargs["ssl_context"] = self.context
        return super().proxy_manager_for(proxy, **kwargs)


session = requests.Session()
session.mount("https://www.av.se/", AVAdapter(max_retries=Retry(
    total=2, backoff_factor=2, status_forcelist=[502, 503, 504], allowed_methods=["GET", "POST"])))


def page(url=URL, data=None, params=None):
    if not url.startswith(URL):
        raise ValueError("Oväntad länk")
    time.sleep(0.6)
    method = "POST" if data else "GET"
    try:
        res = session.request(method, url, data=data, params=params, timeout=40)
    except requests.exceptions.SSLError as error:
        # Undvik URL:er och råa undantag (som kan innehålla detalj-ID:n).
        stack, seen = [error], set()
        while stack:
            cause = stack.pop()
            if id(cause) in seen:
                continue
            seen.add(id(cause))
            if isinstance(cause, ssl.SSLCertVerificationError):
                print("AV certifikatverifiering", method, "kod", getattr(cause, "verify_code", None))
                break
            for value in (cause.__cause__, cause.__context__, getattr(cause, "reason", None), *cause.args):
                if isinstance(value, BaseException):
                    stack.append(value)
        else:
            print("AV TLS-fel", method)
        raise
    res.raise_for_status()
    return BeautifulSoup(res.content, "html.parser", from_encoding="utf-8")


def form_data(doc, code):
    form = doc.select_one("#posting-search-form")
    fields = {e["name"]: e.get("value", "") for e in form.select('input[type=hidden][name]')}
    codes = [o["value"] for o in form.select("#E option[value]") if o["value"] not in ("", "0")]
    if not codes:
        raise ValueError("Branscher saknas")
    fields.update(SelectedCounties=code, Expertises=" ".join(codes),
                  C="0", E="0", ContractorName="", SelectedHitsPerPage="1000")
    return fields


def collect(doc, code, method="POST", recovery=None):
    fields = form_data(doc, code)
    result = page(data=fields) if method == "POST" else page(
        params={k: v for k, v in fields.items() if not k.startswith("_")})
    rows = {}
    total = 0
    for number in range(1, 101):
        main = result.select_one("main")
        trs = main.select("tbody tr")
        if not trs:
            if number == 1 and "Det finns inga filtreringsval för detta sökresultat" in main.get_text(" ", strip=True):
                return {}
            raise ValueError(f"{code} saknar verifierbart sökresultat")
        if [x.get_text(strip=True) for x in main.select("thead th")][:3] != ["Arbetsgivare", "Plats", "Arbetstagare"]:
            raise ValueError("Tabellformat ändrat")
        for tr in trs:
            employer, place, count, *_ = [td.get_text(" ", strip=True) for td in tr.select("td")]
            url = urljoin(URL, tr.select_one("a[href]")["href"])
            key = str(UUID(parse_qs(urlsplit(url).query)["id"][0]))
            if not employer or not place:
                raise ValueError(f"{code} tomt fält")
            total += 1
            item = dict(n=int("".join(count.split())), employer=employer,
                             place=place, url=url, geo=code)
            if key in rows and (recovery is None or rows[key] != item):
                raise ValueError(f"{code} dubblett")
            rows[key] = item
        link = result.select_one('a[rel=next]')
        if not link:
            if any(a.get_text(strip=True) == "Nästa" for a in main.select("a[href]")):
                raise ValueError("Okänd sidindelning")
            if len(rows) < total:
                previous = recovery.get("rows", {})
                if recovery.get("total") != total or any(previous[k] != rows[k] for k in previous.keys() & rows.keys()):
                    previous = {}
                merged = previous | rows
                if len(merged) > total:
                    merged = rows
                recovery.update(total=total, rows=merged)
                print("Sidöverlapp", code, len(rows), len(merged), total)
                if len(merged) != total:
                    raise ValueError(f"{code} dubblett")
                return merged
            return rows
        url = urljoin(URL, link["href"])
        query = parse_qs(urlsplit(url).query)
        if query.get("SelectedCounties") != [code] or query.get("page") != [str(number+1)]:
            raise ValueError("Fel kommun eller sida")
        result = page(url)
    raise ValueError("Ofullständig sidindelning")


def details(doc, name, count):
    main = doc.select_one("main")
    fields = {dt.get_text(strip=True): dt.find_next_sibling("dd").get_text(" ", strip=True)
              for dt in main.select("dt") if dt.find_next_sibling("dd")}
    if fields.get("Kommun", "").casefold() != name.casefold():
        raise ValueError("Kommun avviker")
    sectors = Counter()
    labels = {}
    for li in main.select("li"):
        match = re.match(r"^(\d+)\s+st inom\s+(\d{2})\b", li.get_text(" ", strip=True))
        if match:
            label = li.get_text(" ", strip=True)[match.end():].lstrip(" –-")
            if label:
                labels[match[2]] = label
            sectors[match[2]] += int(match[1])
    missing = sectors.pop("00", 0)
    if sum(sectors.values()) + missing == count and missing:
        sectors["Okänt"] = missing
    return dict(registration=fields.get("Registernummer") or None, labels=labels,
                land=fields.get("Land") or None,
                bransch=dict(sectors) if sectors and sum(sectors.values()) == count else None,
                yrke=fields.get("Yrkeskod") or None)


def day_values(rows):
    result = {"antal": sum(r["n"] for r in rows), "poster": len(rows),
              "arbetsgivarnamn": len({r["employer"] for r in rows}),
              "adresser": len({r["place"] for r in rows})}
    for key in ("land", "bransch", "yrke"):
        counts = Counter()
        for row in rows:
            if key == "bransch" and row.get(key):
                counts.update(row[key])
            else:
                counts[row.get(key) or "Okänt"] += row["n"]
        if sum(counts.values()) != result["antal"]:
            raise ValueError("Felaktig fördelning")
        result[key] = dict(counts)
    return result


def update(month, day, codes, rows):
    # En omkörning kan förbättra täckningen på månadens första mätdag.
    # När fler dagar summerats saknas underlag för att ersätta en enskild dag.
    rows = list(rows)
    national = month.get("00", {})
    if national.get("senast") == day and national["dagar"] == 1:
        current = day_values(rows)
        def known(stats, key):
            return sum(n for k, n in stats[key].items() if k not in ("00", "Okänt"))
        if all(known(current, k) >= known(national, k) for k in ("land", "bransch", "yrke")):
            month.clear()
    groups = defaultdict(list)
    for row in rows:
        for geo in (row["geo"], row["geo"][:2], "00"):
            groups[geo].append(row)
    for geo in sorted(set(codes) | {c[:2] for c in codes} | {"00"}):
        values = day_values(groups[geo])
        stats = month.setdefault(geo, {"dagar": 0})
        if stats.get("senast", "") >= day:
            continue
        stats["senast"] = day
        stats["dagar"] += 1
        n = values.pop("antal")
        stats["min"] = min(stats.get("min", n), n)
        stats["max"] = max(stats.get("max", n), n)
        stats["persondagar"] = stats.get("persondagar", 0) + n
        stats["medel"] = round(stats["persondagar"] / stats["dagar"], 2)
        for key, value in values.items():
            if isinstance(value, dict):
                counts = Counter(stats.get(key, {}))
                counts.update(value)
                stats[key] = dict(counts)
            else:
                stats[key + "_summa"] = stats.get(key + "_summa", 0) + value


def read(path):
    return json.loads(path.read_text()) if path.exists() else {}


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=1) + "\n")


def protected_store(snapshot=None, date=None):
    base = os.environ["ETL_BASE_URL"].rstrip("/")
    if not base.startswith("https://"):
        raise ValueError("ETL kräver HTTPS")
    url = base + "/api/public/jobs/company-data"
    headers = {"Authorization": "Bearer " + os.environ["ETL_PUBLISH_KEY"]}
    query = {"action": "av-postings"}
    if date:
        query["date"] = date
    for attempt in range(3):
        try:
            response = requests.request("POST" if snapshot else "GET", url,
                                        params=None if snapshot else query,
                                        json={**query, **snapshot} if snapshot else None,
                                        headers=headers, timeout=120, allow_redirects=False)
            if response.status_code == 200:
                return response.json()
            if response.status_code < 500:
                raise RuntimeError(f"ETL HTTP {response.status_code}")
        except requests.RequestException:
            pass
        time.sleep(3 * (attempt + 1))
    raise RuntimeError("Skyddad lagring svarade inte")


DETAIL_LIMIT = 3000


def detail_queue(rows, old, today, max_age=30, audit=None):
    required, due, candidates = [], [], []
    for key, row in rows.items():
        prev = old.get(key, {})
        if not prev.get("checked") or any(prev.get(k) != row[k] for k in ("geo", "employer", "place", "n")):
            required.append(key)
            continue
        age = (today - datetime.fromisoformat(prev["checked"]).date()).days
        if age >= max_age or age < 0:
            due.append(key)
            continue
        row.update({k: prev[k] for k in ("land", "bransch", "yrke", "checked", "registration", "labels")})
        candidates.append(key)
    required.sort(key=lambda k: (not rows[k]["geo"].startswith("25"), -rows[k]["n"]))
    due.sort(key=lambda k: old[k]["checked"])
    sample = random.sample(candidates, (len(candidates) + 10) // 20)
    if audit is not None:
        audit.update(required=len(required), due=len(due), eligible=len(candidates),
                     sample=len(sample), max_age=max_age)
    return required + due + sample


def quality(rows, old, pending, audit, day):
    start = audit["required"] + audit["due"]
    checked = [k for k in pending if rows[k].get("checked") == day]
    repeat = [k for k in checked if old.get(k, {}).get("checked") and
              all(rows[k][f] == old[k][f] for f in ("geo", "employer", "place", "n"))]
    audit.update(date=day, checked=len(checked), pending=len(pending)-len(checked),
                 sampled=sum(rows[k].get("checked") == day for k in pending[start:]),
                 branch_changes=sum(rows[k]["bransch"] != old[k]["bransch"] for k in repeat),
                 identity_changes=sum(any(old[k].get(f) != row[f] for f in ("geo", "employer", "place"))
                                      for k, row in rows.items() if k in old),
                 disappeared=len(old.keys() - rows.keys()))


def main():
    zone = ZoneInfo("Europe/Stockholm")
    today = datetime.now(zone).date()
    day = today.isoformat()
    path = Path("data/utstationering") / (day[:7] + ".json")
    month = read(path)
    national = month.get("00", {})
    if national.get("senast") == day:
        print("Dagens observation finns redan i månadssumman")
        return
    doc = page()
    names = {o["value"]: o.get_text(strip=True) for o in doc.select("#C option[value]")
             if re.fullmatch(r"\d{4}", o["value"])}
    if len(names) != 290:
        raise ValueError("Kontrollera kommunlistan")
    previous = protected_store()
    old = previous.get("rows", {})
    # Om databasskrivningen lyckades men Git-pushen avbröts, återskapa
    # månadsvärden från samma uttag utan att ersätta det med ett senare.
    if previous.get("date") == day and old:
        update(month, day, names, old.values())
        write(path, month)
        print("Återställde dagens månadssummor från skyddat uttag")
        return
    consecutive = previous.get("date") == (today - timedelta(days=1)).isoformat()
    rows = {}
    for code in sorted(names, key=lambda c: (not c.startswith("25"), c)):
        recovery = {}
        for attempt in range(6):
            try:
                batch = collect(doc, code, recovery=recovery)
                break
            except requests.HTTPError as error:
                if error.response.status_code == 429 or attempt == 5:
                    raise
            except (requests.RequestException, ValueError) as exc:
                print("Kontroll", code, type(exc).__name__, "överlapp" if recovery else "sökresultat")
                if attempt == 5:
                    raise
            print("Nytt formulärförsök", code)
            doc = page()
        if rows.keys() & batch.keys():
            raise ValueError(f"{code} överlappande ID mellan kommuner")
        rows.update(batch)
        print(code, len(batch))
    if not rows or len(rows) < len(old) * 0.6:
        raise ValueError("Oväntat bortfall")
    audit_path = path.parent.parent / "utstationering-kontroller" / (day[:7] + ".json")
    audit_month = read(audit_path)
    last_month = (today.replace(day=1) - timedelta(days=1)).isoformat()[:7]
    history = {**read(audit_path.with_name(last_month + ".json")), **audit_month}
    recent_change = any(r["branch_changes"] and (today - timedelta(days=30)).isoformat() <= d < day
                        for d, r in history.items())
    audit = {"gap": not consecutive}
    pending = detail_queue(rows, old if consecutive else {}, today, 7 if recent_change else 30, audit)
    print("Detaljer i kö", len(pending), "tak", DETAIL_LIMIT)
    errors = 0
    for key in pending[:DETAIL_LIMIT]:
        row = rows[key]
        try:
            row.update(details(page(row["url"]), names[row["geo"]], row["n"]))
            row["checked"] = day
        except (ValueError, requests.RequestException, AttributeError) as exc:
            errors += 1
            if isinstance(exc, requests.HTTPError) and exc.response.status_code == 429:
                break
            if errors >= 10:
                break
    if datetime.now(zone).date() != today:
        raise ValueError("Datumbyte under hämtningen")
    for row in rows.values():
        del row["url"]
    print("Poster", len(rows), "kontrollerade", sum("checked" in r for r in rows.values()), "detaljfel", errors)
    quality(rows, old if consecutive else {}, pending, audit, day)
    audit["errors"] = errors
    audit_month[day] = audit
    print("Kontroll", audit)
    state = {"date": day, "rows": rows}
    if protected_store(state).get("stored") != len(rows) or protected_store(date=day) != state:
        raise RuntimeError("Avvikelse vid återläsning av skyddat uttag")
    write(audit_path, audit_month)
    update(month, day, names, rows.values())
    write(path, month)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        # Undvik att skriva ut adresser, URL:er och registervärden vid fel.
        raise SystemExit("Insamling avbruten: " + type(error).__name__) from None

