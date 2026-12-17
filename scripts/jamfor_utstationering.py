"""Jämför ett lokalt AV-uttag med en dagsobservation. Inga individuppgifter skrivs ut."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path


def compare(records, snapshot, geo):
    day = date.fromisoformat(snapshot["date"])
    online = [v for v in snapshot["rows"].values() if v["geo"].startswith(geo)]
    persons = set()
    employers = set()
    counts = Counter()
    dimensions = {k: defaultdict(set) for k in ("sni", "land", "yrkeskod")}
    for row in records:
        if geo and not row["kommun"].strip().startswith(geo):
            continue
        try:
            start = date.fromisoformat(row["start"].strip())
            end = date.fromisoformat(row["slut"].strip())
        except (ValueError, AttributeError):
            counts["ogiltig_period"] += 1
            continue
        if start > end:
            counts["ogiltig_period"] += 1
            continue
        if not start <= day <= end:
            continue
        counts["aktiva_rader"] += 1
        employer = row.get("arbetsgivar_id", "").strip()
        if employer:
            employers.add(employer)
        person = row["arbetstagar_id"].strip()
        if not person:
            counts["saknar_id"] += 1
            continue
        persons.add(person)
        for key, groups in dimensions.items():
            value = row.get(key, "").strip() or "Okänt"
            groups[value].add(person)
    n = sum(v["n"] for v in online)
    return dict(datum=day.isoformat(), geografi=geo or "00",
                webb_antal=n, webb_poster=len(online),
                register_rader=counts["aktiva_rader"],
                webb_minus_registerrader=n-counts["aktiva_rader"],
                unika_arbetstagar_id=len(persons), unika_arbetsgivar_id=len(employers),
                utan_arbetstagar_id=counts["saknar_id"],
                ogiltiga_perioder=counts["ogiltig_period"],
                unika_id_per_grupp={key: {k: len(v) for k, v in groups.items()}
                                    for key, groups in dimensions.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("register", type=Path)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--geo", default="00")
    args = parser.parse_args()
    snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))
    geo = "" if args.geo == "00" else args.geo
    if geo and (len(geo) not in (2, 4) or not geo.isdigit()):
        parser.error("Ange läns- eller kommunkod")
    with args.register.open(encoding="utf-8-sig", newline="") as stream:
        records = csv.DictReader(stream, delimiter=";")
        required = {"start", "slut", "arbetstagar_id"}
        if geo:
            required.add("kommun")
        if not required.issubset(records.fieldnames or []):
            parser.error("Kontrollera kolumnnamnen i registeruttaget")
        if geo and any(len(r["kommun"].strip()) != 4 or not r["kommun"].strip().isdigit()
                       for r in records):
            parser.error("Kommun måste ha fyra siffror på alla rader")
        stream.seek(0)
        print(json.dumps(compare(csv.DictReader(stream, delimiter=";"), snapshot, geo),
                         ensure_ascii=False, indent=2))

