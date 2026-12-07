#!/usr/bin/env python3
"""Import AF Yrkesbarometern editions via existing authenticated period-batch API.

Each edition is a separate period. Existing editions are kept when a new
current file supersedes an earlier one. All original row fields are retained
as canonical JSON in dimensions (not converted into false numeric measures).
"""
import argparse
import collections
import datetime
import hashlib
import json
import math
import os
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from etl_af_yrkesbarometer_archive import BASE, SOURCES, fetch
from etl_af_yrkesbarometer_relations import EDITION, NEW_ID, RELATION_FILE, read_relations

INDICATOR = "af-yrkesbarometern"
CHUNK_ROWS = 400
COUNTIES = set("01 03 04 05 06 07 08 09 10 12 13 14 17 18 19 20 21 22 23 24 25".split())


def canonical(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)


def unwrap(obj):
    if isinstance(obj, list):
        return obj
    if isinstance(obj, dict):
        candidates = [v for v in obj.values() if isinstance(v, list) and v and isinstance(v[0], dict)]
        if len(candidates) == 1:
            return candidates[0]
    raise ValueError("Källans JSON-struktur kan inte entydigt tolkas")


def normalize_region(value):
    s = str(value).strip()
    if s in COUNTIES or s == "00":
        return s
    if s.lower() in ("riket", "hela riket", "sverige"):
        return "00"
    raise ValueError("Okänd länskod: " + repr(s))


def edition_period(row, fallback):
    # Always prefer the source's publication edition; the current filename
    # is not itself a durable period identity.
    raw = row.get("omgang")
    if raw is None or str(raw).strip() == "":
        if fallback == "current":
            raise ValueError("Aktuell källa saknar 'omgang'; importen stoppas")
        return fallback
    s = str(raw).strip()
    if not EDITION.fullmatch(s):
        raise ValueError("Ogiltig publiceringsomgång")
    return s


def prepare(entries, relation_entries=None):
    relations = {}
    relation_entries = relation_entries or {}
    grouped = collections.defaultdict(list)
    fingerprints = {}
    for edition, (filename, body) in sorted(relation_entries.items()):
        relations[edition] = read_relations(body, edition)
        fingerprints[f"{edition}/{filename}"] = hashlib.sha256(body).hexdigest()
    for filename, fallback, content in entries:
        rows = unwrap(json.loads(content))
        if not rows or not all(isinstance(row, dict) for row in rows):
            raise ValueError("Tom eller inkonsekvent källfil: " + filename)
        for i, row in enumerate(rows):
            for key in ("lan", "omgang", "jobbmojligheter", "rekryteringssituation", "prognos"):
                if key not in row:
                    raise ValueError(f"Fältet {key!r} saknas i {filename}")
            period = edition_period(row, fallback)
            if fallback != "current" and period != fallback:
                raise ValueError(f"Källfilen {filename} har omgång {period}, väntade {fallback}")
            geo = normalize_region(row["lan"])
            modern = "yb_id" in row
            occupation_id = row.get("yb_id") if modern else row.get("yb_concept_id")
            if (not isinstance(occupation_id, str) or not occupation_id.strip()
                    or (modern and not NEW_ID.fullmatch(occupation_id))):
                raise ValueError(f"Ogiltigt yrkes-id i {filename}, rad {i + 1}")
            if modern and (period not in relations or occupation_id not in relations[period][1]):
                raise ValueError(f"yb_id saknar relation i {period}: {occupation_id}")
            original = canonical(row)
            # The complete source row is losslessly preserved; JSON objects
            # or arrays need string encoding for the existing dimensions API.
            dims = {
                "edition": period,
                "yb_concept_id": occupation_id,  # Internal key name retained for existing readers.
                "row_json": original,
                "source_file": filename,
                "row_index": i,
            }
            if modern:
                relation_version, pairs = relations[period]
                dims.update(yb_id=occupation_id, yb_relation_taxonomy=relation_version,
                            yb_ssyk4=canonical(pairs[occupation_id]))
            observation = {"geo_code": geo, "period": period,
                           "value": None, "dimensions": dims}
            grouped[period].append(observation)
        fingerprints[filename] = hashlib.sha256(content).hexdigest()
    for period, rows in grouped.items():
        regions = {x["geo_code"] for x in rows}
        if "25" not in regions or "00" not in regions:
            raise ValueError("Norrbotten eller Riket saknas för period " + period)
        rows.sort(key=lambda x: (x["geo_code"], x["dimensions"]["yb_concept_id"],
                                 x["dimensions"]["source_file"], x["dimensions"]["row_index"]))
        # Source editions are expected to be distinct. Detect unexpected
        # duplicate occupation/geography IDs rather than silently aggregate.
        ids = [(r["geo_code"], r["dimensions"]["yb_concept_id"]) for r in rows]
        if len(ids) != len(set(ids)):
            raise ValueError("Dubbla yrkes-/länbedömningar inom omgång " + period)
    return dict(sorted(grouped.items())), fingerprints


API_ERROR_LABELS = frozenset({
    "Batch start failed", "Chunk rejected", "Finalize failed", "Abort failed",
    "Resume failed", "Resume progress failed", "Lookup failed",
    "Too many requests", "Unauthorized", "Invalid payload",
})


class ImportAPIError(RuntimeError):
    def __init__(self, path, status, label="", code=""):
        self.status = status
        self.label = label
        detail = "; ".join(x for x in (label, code) if x)
        super().__init__(f"Import-API {path.split('?', 1)[0]} svarade HTTP {status}"
                         + (f": {detail}" if detail else ""))


def api_error_detail(error):
    # GitHub Actions logs may be public. Never copy a raw SQL error there.
    try:
        payload = json.loads(error.read(4096))
    except (OSError, ValueError):
        return "", ""
    if not isinstance(payload, dict):
        return "", ""
    label, code = payload.get("error"), payload.get("code")
    return (
        label if isinstance(label, str) and label in API_ERROR_LABELS else "",
        code if isinstance(code, str) and len(code) == 5
        and all(c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789" for c in code) else "",
    )


def api_request(path, payload=None, safe=True):
    base = os.environ.get("ETL_BASE_URL", "").rstrip("/")
    secret = os.environ.get("ETL_PUBLISH_KEY", "")
    if not base or not secret:
        raise ValueError("ETL_BASE_URL och ETL_PUBLISH_KEY krävs vid publicering")
    body = canonical(payload).encode("utf-8") if payload is not None else None
    for attempt in range(5 if safe else 1):
        try:
            req = urllib.request.Request(base + "/api/public/jobs/" + path, body,
                  {"Content-Type": "application/json", "User-Agent": "Kompetensarena-ETL/1.0", "Authorization": "Bearer " + secret},
                  method="POST" if body is not None else "GET")
            with urllib.request.urlopen(req, timeout=120) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            with error:
                if not safe or attempt == 4 or error.code not in (429, 502, 503, 504):
                    raise ImportAPIError(path, error.code, *api_error_detail(error)) from None
        except (urllib.error.URLError, TimeoutError):
            if not safe or attempt == 4:
                raise RuntimeError("Import-API kunde inte nås") from None
        time.sleep(min(45, 3 * (2 ** attempt)))


def post(path, payload, safe=True):
    return api_request(path, payload, safe=safe)


def start_or_resume_batch(import_key, expected_rows, expected_chunks):
    try:
        batch = post("etl-batch/start", {
            "indicator_id": INDICATOR, "source": "AF Yrkesbarometern",
            "mode": "full", "import_key": import_key,
            "expected_rows": expected_rows, "expected_chunks": expected_chunks,
        }, safe=False)
        return batch["batch_id"], 0
    except ImportAPIError as error:
        if error.status != 409:
            raise
        query = urllib.parse.urlencode({"indicator_id": INDICATOR, "import_key": import_key})
        resume = api_request("etl-batch/resume-history?" + query, safe=False)
        if not isinstance(resume, dict):
            raise RuntimeError("HTTP 409: Ingen återupptagbar batch med samma importnyckel") from error
        index, batch_id, status = (resume.get(k) for k in ("next_chunk_index", "id", "status"))
        if (not isinstance(batch_id, str) or not batch_id
                or resume.get("indicator_id") != INDICATOR or resume.get("replace_period") is not None
                or resume.get("expected_rows") != expected_rows
                or resume.get("expected_chunks") != expected_chunks
                or type(index) is not int or not 0 <= index <= expected_chunks
                or resume.get("received_chunks") != index
                or resume.get("received_rows") != min(index * CHUNK_ROWS, expected_rows)
                or status not in ("failed", "started", "receiving", "ready")):
            raise RuntimeError("HTTP 409: Batchens verifierade framsteg stämmer inte med importen") from error
        if status == "failed":
            reopened = post("etl-batch/resume-history", {"batch_id": batch_id}, safe=False)
            if (not isinstance(reopened, dict) or reopened.get("batch_id") != batch_id
                    or reopened.get("indicator_id") != INDICATOR
                    or reopened.get("expected_rows") != expected_rows
                    or reopened.get("expected_chunks") != expected_chunks
                    or reopened.get("received_chunks") != index
                    or reopened.get("received_rows") != resume["received_rows"]
                    or reopened.get("status") not in ("started", "receiving", "ready")):
                raise RuntimeError("Återöppnad batch stämmer inte med verifierad import") from error
        print(f"Återupptar snapshot från verifierad chunk {index}/{expected_chunks}", flush=True)
        return batch_id, index


def source_head(filename="yrkesbarometer.json"):
    """Cheap file version check; falls back to a full check if unreliable."""
    url = BASE + filename
    request = urllib.request.Request(url, method="HEAD", headers={
        "User-Agent": "Kompetensarena-ETL/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            headers = response.headers
            return {
                "etag": headers.get("ETag") or "",
                "last_modified": headers.get("Last-Modified") or "",
                "content_length": headers.get("Content-Length") or "",
            }
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError):
        return None


def head_is_unchanged(previous, current):
    """Only trust HEAD if a version-bearing header exists on both sides."""
    if not isinstance(previous, dict) or not isinstance(current, dict):
        return False
    version_keys = ("etag", "last_modified")
    if not any(previous.get(k) and current.get(k) for k in version_keys):
        return False
    return previous == current


def state_get():
    base = os.environ.get("ETL_BASE_URL", "").rstrip("/")
    secret = os.environ.get("ETL_PUBLISH_KEY", "")
    if not base or not secret:
        raise ValueError("Missing ETL_BASE_URL or ETL_PUBLISH_KEY")
    url = base + "/api/public/jobs/source-state?" + urllib.parse.urlencode(
        {"source_id": "af-yrkesbarometer"})
    req = urllib.request.Request(url, headers={
        "User-Agent": "Kompetensarena-ETL/1.0",
        "Authorization": "Bearer " + secret,
        "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as response:
        return json.load(response).get("state") or {}


def record_source_status(status, period, fingerprints, rows, message=None):
    body = {"source_id": "af-yrkesbarometer", "status": status,
            "latest_available_period": period,
            "details": {"file_sha256": fingerprints, "rows": rows,
                        "schema": "yb-full-v2", "editions": sorted(EDITION_KEYS),
                        "current_head": CURRENT_HEAD, "current_relation_head": CURRENT_RELATION_HEAD}}
    if status == "succeeded":
        body["latest_successful_period"] = period
    if message:
        body["error_message"] = message[:500]
    return post("source-state", body, safe=False)


def should_publish(state, fingerprints):
    details = state.get("details") or {}
    return (state.get("last_status") != "succeeded"
            or details.get("file_sha256") != fingerprints)


def relation_sources(entries, archive):
    """Never join a historical assessment with the mutable current relations file."""
    result = {}
    for filename, fallback, content in entries:
        rows = unwrap(json.loads(content))
        modern_editions = {edition_period(row, fallback) for row in rows if "yb_id" in row}
        for edition in sorted(modern_editions):
            if edition in result:
                raise ValueError(f"Dubbla källfiler för omgång {edition}")
            if fallback == "current":
                result[edition] = (RELATION_FILE, fetch(BASE + RELATION_FILE)[0])
            else:
                path = archive / f"yrkesbarometer_relationer_{edition}.json"
                if not path.is_file():
                    raise ValueError(f"Officiell arkiverad relationsfil saknas för {edition}: {path}")
                result[edition] = (path.name, path.read_bytes())
    return result


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=("validate", "publish", "check", "review"), default="validate")
    p.add_argument("--report", default="artifacts/af-yrkesbarometer-import-report.json")
    p.add_argument("--relations-archive", type=pathlib.Path, default=pathlib.Path("data/af/yrkesbarometer-relationer"))
    args = p.parse_args()
    global CURRENT_HEAD, CURRENT_RELATION_HEAD
    CURRENT_HEAD = source_head() if args.mode in ("check", "publish", "review") else None
    state = state_get() if args.mode in ("check", "review", "publish") else {}
    details = state.get("details") or {}
    tracks_relations = any(k.endswith("/" + RELATION_FILE)
                           for k in (details.get("file_sha256") or {}))
    CURRENT_RELATION_HEAD = source_head(RELATION_FILE) if tracks_relations else None
    # HEAD avoids downloading every historical file on ordinary check days.
    unchanged_relations = (not tracks_relations or head_is_unchanged(
        details.get("current_relation_head"), CURRENT_RELATION_HEAD))
    if (args.mode == "check" and state.get("last_status") == "succeeded"
            and unchanged_relations and head_is_unchanged(details.get("current_head"), CURRENT_HEAD)):
        print("Unchanged source HTTP metadata: no download or database write", flush=True)
        report = {"mode": args.mode, "status": "no_change", "method": "head"}
        output = pathlib.Path(args.report)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(canonical(report) + "\n", encoding="utf-8")
        return
    entries = []
    for relative, edition in SOURCES:
        body, _, _ = fetch(BASE + relative)
        entries.append((pathlib.Path(relative).name, edition, body))
    # When a newer current edition arrives, fetch earlier 2026+ editions
    # from the historical archive before building the replacement snapshot.
    latest_current = max(edition_period(row, "current") for row in unwrap(json.loads(entries[-1][2])))
    latest_year = int(latest_current[:4])
    for year in range(2026, latest_year + 1):
        for half in (1, 2):
            edition = f"{year}-{half}"
            if edition >= latest_current:
                continue
            relative = f"historiska/yrkesbarometer_{edition}.json"
            body, _, _ = fetch(BASE + relative)
            entries.append((pathlib.Path(relative).name, edition, body))
    relation_entries = relation_sources(entries, args.relations_archive)
    grouped, fingerprints = prepare(entries, relation_entries)
    report = {"mode": args.mode, "file_sha256": fingerprints,
              "editions": {k: {"rows": len(v), "norrbotten": sum(r["geo_code"] == "25" for r in v),
                               "riket": sum(r["geo_code"] == "00" for r in v)}
                           for k, v in grouped.items()}}
    report["relations_editions"] = sorted(relation_entries)
    print(canonical(report), flush=True)
    global EDITION_KEYS
    EDITION_KEYS = list(grouped)
    latest = max(grouped)
    total_rows = sum(len(x) for x in grouped.values())
    if args.mode in ("check", "review", "publish"):
        previous_editions = set((state.get("details") or {}).get("editions") or [])
        missing_editions = previous_editions - set(grouped)
        if missing_editions:
            raise ValueError("Previously published editions missing: " +
                             ", ".join(sorted(missing_editions)))
        if args.mode != "publish" and not should_publish(state, fingerprints):
            print("Inga ändringar sedan senaste lyckade publicering", flush=True)
            report["status"] = "no_change"
            output = pathlib.Path(args.report)
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(canonical(report) + "\n", encoding="utf-8")
            return
        print("Ny eller ändrad källdata: full snapshot behövs", flush=True)
    if relation_entries and args.mode != "validate" and os.environ.get("YB_RELATIONS_READY") != "true":
        report.update(status="validation_only", reason="Ny publicering spärrad tills relationsmigreringen är verifierad")
        output = pathlib.Path(args.report)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(canonical(report) + "\n", encoding="utf-8")
        print(report["reason"], flush=True)
        if args.mode == "publish":
            raise RuntimeError(report["reason"])
        return
    if args.mode in ("publish", "check", "review"):
        # A full snapshot supports the initial load as well as future new
        # editions. replace_period cannot add previously unseen editions.
        observations = [row for period in grouped for row in grouped[period]]
        total_chunks = math.ceil(len(observations) / CHUNK_ROWS)
        spec = {"schema": "yb-full-v2", "fingerprints": fingerprints,
                "chunk_size": CHUNK_ROWS, "indicator": INDICATOR}
        import_key = hashlib.sha256(canonical(spec).encode("utf-8")).hexdigest()
        print(f"Full snapshot: {len(observations)} rows, {total_chunks} chunks", flush=True)
        batch_id = None
        try:
            batch_id, next_chunk = start_or_resume_batch(import_key, len(observations), total_chunks)
            for index in range(next_chunk, total_chunks):
                post("etl-batch/chunk", {
                    "batch_id": batch_id, "indicator_id": INDICATOR,
                    "chunk_index": index,
                    "observations": observations[index * CHUNK_ROWS:(index + 1) * CHUNK_ROWS],
                })
                if (index + 1) % 10 == 0 or index + 1 == total_chunks:
                    print(f"Staged {index + 1}/{total_chunks} chunks", flush=True)
            try:
                post("etl-batch/finalize", {"batch_id": batch_id}, safe=False)
            except ImportAPIError as error:
                if error.label == "Finalize failed":
                    # The server stored the DB diagnosis. Keep this batch
                    # resumable and don't overwrite the error by aborting.
                    batch_id = None
                raise
            batch_id = None
            report["published"] = list(grouped)
            record_source_status("succeeded", latest, fingerprints, total_rows)
            report["status"] = "succeeded"
        except Exception as error:
            report["error"] = str(error)
            try:
                record_source_status("failed", latest, fingerprints, total_rows, str(error))
            except Exception:
                print("Could not record source failure", flush=True)
            if batch_id:
                try:
                    post("etl-batch/abort", {"batch_id": batch_id,
                         "reason": "Yrkesbarometer full snapshot failed"})
                except Exception:
                    print("Warning: failed batch could not be aborted", flush=True)
            raise
        finally:
            output = pathlib.Path(args.report)
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(canonical(report) + "\n", encoding="utf-8")
    output = pathlib.Path(args.report)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(canonical(report) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
