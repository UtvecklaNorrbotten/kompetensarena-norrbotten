"""Validate AF's edition-specific job-title relationships without aggregating assessments."""
import collections
import json
import re

RELATION_FILE = "yrkesbarometer_relationer.json"
EDITION = re.compile(r"20\d{2}-[12]")
NEW_ID = re.compile(r"yb_[A-Za-z0-9_-]+")


def read_relations(body, edition):
    data = json.loads(body)
    if not isinstance(data, dict):
        raise ValueError("Yrkesbarometerns relationsfil måste vara ett JSON-objekt")
    info, rows = data.get("information"), data.get("relationer")
    if not isinstance(info, dict) or str(info.get("omgang")) != edition:
        raise ValueError(f"Relationsfilen har inte samma omgång som bedömningarna ({edition})")
    version = info.get("baserat_pa_tax")
    if type(version) not in (int, str) or not re.fullmatch(r"[0-9]+", str(version)):
        raise ValueError(f"Relationsfilen saknar giltig taxonomiversion ({edition})")
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"Relationsfilen saknar yrkesrelationer ({edition})")
    pairs = collections.defaultdict(set)
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise ValueError(f"Ogiltig relationsrad {index} ({edition})")
        yb_id, ssyk = row.get("yb_id"), row.get("ssyk")
        if not isinstance(yb_id, str) or not NEW_ID.fullmatch(yb_id):
            raise ValueError(f"Ogiltigt yb_id på relationsrad {index} ({edition})")
        if not isinstance(ssyk, str) or not re.fullmatch(r"[0-9]{4}", ssyk):
            raise ValueError(f"Ogiltig SSYK-kod på relationsrad {index} ({edition})")
        pairs[yb_id].add(ssyk)
    return str(version), {key: sorted(values) for key, values in sorted(pairs.items())}
