import io
import json
import unittest
import urllib.error
from unittest.mock import patch

from test_af_yrkesbarometer import yb


class RetryTests(unittest.TestCase):
    KEY = "a" * 64
    ID = "00000000-0000-0000-0000-000000000001"

    def progress(self, status="failed", index=3, **changes):
        return {**{"id": self.ID, "indicator_id": yb.INDICATOR, "replace_period": None,
                   "status": status, "expected_rows": 877, "expected_chunks": 3,
                   "next_chunk_index": index, "received_chunks": index,
                   "received_rows": min(index * yb.CHUNK_ROWS, 877)}, **changes}

    def test_fresh_batch_starts_at_zero(self):
        with patch.object(yb, "post", return_value={"batch_id": self.ID}) as post:
            self.assertEqual(yb.start_or_resume_batch(self.KEY, 877, 3), (self.ID, 0))
            self.assertEqual(post.call_args.args[1]["import_key"], self.KEY)

    def test_failed_complete_snapshot_reopens_exact_key(self):
        resume = self.progress()
        reopened = {**resume, "batch_id": self.ID, "status": "ready"}
        conflict = yb.ImportAPIError("etl-batch/start", 409)
        with patch.object(yb, "post", side_effect=[conflict, reopened]) as post, \
             patch.object(yb, "api_request", return_value=resume) as get:
            self.assertEqual(yb.start_or_resume_batch(self.KEY, 877, 3), (self.ID, 3))
            self.assertIn("indicator_id=af-yrkesbarometern&import_key=" + self.KEY, get.call_args.args[0])
            self.assertEqual(post.call_args.args, ("etl-batch/resume-history", {"batch_id": self.ID}))

    def test_open_snapshot_resumes_partial_progress_without_reopen(self):
        conflict = yb.ImportAPIError("etl-batch/start", 409)
        with patch.object(yb, "post", side_effect=conflict) as post, \
             patch.object(yb, "api_request", return_value=self.progress("receiving", 1)):
            self.assertEqual(yb.start_or_resume_batch(self.KEY, 877, 3), (self.ID, 1))
            self.assertEqual(post.call_count, 1)

    def test_invalid_match_is_never_reopened(self):
        for invalid in [None, self.progress(received_rows=1), self.progress(expected_chunks=5),
                        self.progress(status="succeeded"), self.progress(index=4),
                        self.progress(indicator_id="wrong")]:
            with self.subTest(invalid=invalid):
                conflict = yb.ImportAPIError("etl-batch/start", 409)
                with patch.object(yb, "post", side_effect=conflict) as post, \
                     patch.object(yb, "api_request", return_value=invalid):
                    with self.assertRaisesRegex(RuntimeError, "HTTP 409"):
                        yb.start_or_resume_batch(self.KEY, 877, 3)
                    self.assertEqual(post.call_count, 1)

    def test_other_http_error_never_attempts_resume(self):
        with patch.object(yb, "post", side_effect=yb.ImportAPIError("etl-batch/start", 422)), \
             patch.object(yb, "api_request") as get:
            with self.assertRaisesRegex(yb.ImportAPIError, "422"):
                yb.start_or_resume_batch(self.KEY, 877, 3)
            get.assert_not_called()

    def test_public_diagnostic_contains_only_allowlisted_label_and_sqlstate(self):
        content = json.dumps({"error": "Finalize failed", "code": "23503",
                              "message": "sensitive-text\n" + "a" * 1000}).encode()
        error = urllib.error.HTTPError("https://invalid.test", 422, "test", {}, io.BytesIO(content))
        with patch.dict(yb.os.environ, {"ETL_BASE_URL": "https://invalid.test",
                                        "ETL_PUBLISH_KEY": "credentials-not-for-logs"}), \
             patch.object(yb.urllib.request, "urlopen", side_effect=error):
            with self.assertRaises(yb.ImportAPIError) as caught:
                yb.post("etl-batch/finalize", {"batch_id": self.ID}, safe=False)
        message = str(caught.exception)
        self.assertIn("Finalize failed; 23503", message)
        self.assertNotIn("sensitive-text", message)
        self.assertNotIn("credentials-not-for-logs", message)
        self.assertNotIn("\n", message)
        bad = io.BytesIO(b'{"error":"unrecognized raw error","code":"incorrect"}')
        self.assertEqual(yb.api_error_detail(bad), ("", ""))
