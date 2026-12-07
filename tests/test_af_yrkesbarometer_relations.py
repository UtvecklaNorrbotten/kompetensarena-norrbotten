import json
import pathlib
import tempfile
import unittest
from unittest.mock import patch

from test_af_yrkesbarometer import yb


def encode(value):
    return json.dumps(value).encode()


def assessments():
    return [{"omgang": "2026-2", "lan": geo, "yb_id": identifier,
             "jobbmojligheter": "ok", "rekryteringssituation": situation,
             "prognos": "oförändrad"}
            for geo in ("00", "25")
            for identifier, situation in (("yb_a", "brist"), ("yb_b", "överskott"))]


def relations(edition="2026-2"):
    return encode({"information": {"omgang": edition, "baserat_pa_tax": 32},
                   "relationer": [{"yb_id": a, "ssyk": b, "yrkesbenamning": title}
                                  for a, b, title in (("yb_a", "4119", "Titel 1"),
                                                      ("yb_a", "4119", "Titel 2"),
                                                      ("yb_a", "0123", "Titel 3"),
                                                      ("yb_b", "4119", "Titel 4"))]})


class RelationsTests(unittest.TestCase):
    def test_preserves_occupation_and_raw_row_with_shared_ssyk(self):
        rows = assessments()
        groups, fingerprints = yb.prepare(
            [("yrkesbarometer.json", "current", encode(rows))],
            {"2026-2": (yb.RELATION_FILE, relations())})
        self.assertEqual(len(groups["2026-2"]), 4)
        self.assertIn("2026-2/" + yb.RELATION_FILE, fingerprints)
        a, b = [o["dimensions"] for o in groups["2026-2"] if o["geo_code"] == "00"]
        self.assertEqual(a["yb_concept_id"], "yb_a")
        self.assertEqual(b["yb_concept_id"], "yb_b")
        self.assertEqual(json.loads(a["yb_ssyk4"]), ["0123", "4119"])
        self.assertEqual(json.loads(b["yb_ssyk4"]), ["4119"])
        self.assertEqual(a["yb_relation_taxonomy"], "32")
        self.assertEqual(json.loads(a["row_json"]), rows[0])
        self.assertEqual(json.loads(b["row_json"])["rekryteringssituation"], "överskott")

    def test_rejects_wrong_edition_and_unmatched_occupation(self):
        entries = [("yrkesbarometer.json", "current", encode(assessments()))]
        with self.assertRaisesRegex(ValueError, "samma omgång"):
            yb.prepare(entries, {"2026-2": (yb.RELATION_FILE, relations("2026-1"))})
        with self.assertRaisesRegex(ValueError, "saknar relation"):
            yb.prepare(entries)
        body = json.loads(relations())
        body["relationer"].pop()
        with self.assertRaisesRegex(ValueError, "yb_b"):
            yb.prepare(entries, {"2026-2": (yb.RELATION_FILE, encode(body))})

    def test_historic_edition_never_reads_current_relation_file(self):
        entries = [("yrkesbarometer_2026-2.json", "2026-2", encode(assessments()))]
        with tempfile.TemporaryDirectory() as directory, patch.object(yb, "fetch") as fetch:
            path = pathlib.Path(directory)
            with self.assertRaisesRegex(ValueError, "arkiverad relationsfil saknas"):
                yb.relation_sources(entries, path)
            name = "yrkesbarometer_relationer_2026-2.json"
            (path / name).write_bytes(relations())
            self.assertEqual(yb.relation_sources(entries, path), {"2026-2": (name, relations())})
            fetch.assert_not_called()

    def test_new_format_does_not_write_before_deployment(self):
        with tempfile.TemporaryDirectory() as directory:
            output = pathlib.Path(directory) / "report.json"
            with patch.object(yb.sys, "argv", ["yb", "--mode", "check", "--report", str(output)]), \
                 patch.object(yb, "SOURCES", [("yrkesbarometer.json", "current")]), \
                 patch.object(yb, "source_head", return_value=None), \
                 patch.object(yb, "state_get", return_value={}), \
                 patch.object(yb, "fetch", side_effect=[
                     (encode(assessments()), None, None),
                     (encode([{**{k: v for k, v in row.items() if k != "yb_id"},
                               "omgang": "2026-1", "yb_concept_id": row["yb_id"]}
                              for row in assessments()]), None, None),
                     (relations(), None, None)]), \
                 patch.dict(yb.os.environ, {"YB_RELATIONS_READY": ""}), \
                 patch.object(yb, "post") as post:
                yb.main()
            self.assertEqual(json.loads(output.read_text())["status"], "validation_only")
            post.assert_not_called()
