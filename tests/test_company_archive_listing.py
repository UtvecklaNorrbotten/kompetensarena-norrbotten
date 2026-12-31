"""Synthetic public archive-listing responses; no source or production writes."""
import contextlib
import http.client
import io
import sys
import unittest
import urllib.parse
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from company_accounts import import_accounts, source

P = source.LISTING_PREFIX
A, B, C = (P + name for name in ('a.zip', 'b.zip', 'c.zip'))
CURSOR = P + 'b.zip:opaque-supplier-cursor'
NS = 'http://s3.amazonaws.com/doc/2006-03-01/'


def listing(keys=(A,), *, truncated='false', marker='', cursor=None, prefix=P,
            delimiter=source.LISTING_DELIMITER, max_keys='1000',
            etag='"synthetic-etag"', size='1234', modified='2026-12-01T10:00:00Z'):
    root = ET.Element('ListBucketResult', xmlns=NS)
    for tag, value in (('Prefix', prefix), ('Delimiter', delimiter), ('Marker', marker),
                       ('MaxKeys', max_keys), ('IsTruncated', truncated)):
        if value is not None:
            ET.SubElement(root, tag).text = value
    if cursor is not None:
        ET.SubElement(root, 'NextMarker').text = cursor
    for key in keys:
        row = ET.SubElement(root, 'Contents')
        for tag, value in (('Key', key), ('ETag', etag), ('Size', size), ('LastModified', modified)):
            if value is not None:
                ET.SubElement(row, tag).text = value
    return ET.tostring(root, encoding='utf-8', xml_declaration=True)


class Response(io.BytesIO):
    def __init__(self, data, *, status=200, media='application/xml; charset=utf-8', length=None):
        super().__init__(data)
        self.status = status
        self.headers = {'Content-Type': media}
        if length is not None:
            self.headers['Content-Length'] = str(length)


class BrokenRead(Response):
    def read(self, size=-1):
        raise http.client.IncompleteRead(b'synthetic-private-response', 100)


class ArchiveListing(unittest.TestCase):
    def get_archives(self, responses):
        log = io.StringIO()
        with patch.object(source, 'request', side_effect=responses) as request, \
             patch.object(source.time, 'sleep') as sleep, contextlib.redirect_stdout(log):
            data = list(source.archives())
        return data, request, sleep, log.getvalue()

    def test_well_formed_listing_retains_etag_and_size(self):
        data, request, sleep, log = self.get_archives([Response(listing())])
        self.assertEqual(data, [{'key': A, 'etag': '"synthetic-etag"', 'size': 1234,
                                 'modified': '2026-12-01T10:00:00Z'}])
        self.assertEqual(request.call_count, 1)
        self.assertEqual(sleep.call_count, 0)
        self.assertEqual(log, '')

    def test_malformed_xml_retry_recovers_and_never_logs_body(self):
        malformed = b'<ListBucketResult><bad>synthetic-private-response</ListBucketResult>'
        data, request, sleep, log = self.get_archives([Response(malformed), Response(listing())])
        self.assertEqual([x['key'] for x in data], [A])
        self.assertEqual(request.call_count, 2)
        sleep.assert_called_once_with(1)
        self.assertIn('invalid_xml', log)
        self.assertNotIn('synthetic-private-response', log)

    def test_retries_exact_second_page_cursor_without_duplicating_catalog(self):
        first = listing((A, B), truncated='true', cursor=CURSOR)
        second = listing((C,), marker=CURSOR)
        data, request, sleep, log = self.get_archives([
            Response(first), Response(b'<html>synthetic-private-response</html>', media='text/html'),
            BrokenRead(b''), Response(second, length=len(second))])
        self.assertEqual([x['key'] for x in data], [A, B, C])
        urls = [call.args[0] for call in request.call_args_list]
        self.assertEqual(urls[1:], [urls[1]] * 3)
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(urls[1]).query)
        self.assertEqual(query['marker'], [CURSOR])
        self.assertEqual([c.args[0] for c in sleep.call_args_list], [1, 2])
        self.assertIn('unexpected_html_response', log)
        self.assertIn('incomplete_or_failed_read', log)
        self.assertNotIn('synthetic-private-response', log)

    def test_second_page_persistent_failure_exposes_no_partial_catalog(self):
        first = Response(listing((A, B), truncated='true', cursor=CURSOR))
        log = io.StringIO()
        failures = [Response(b'<bad>synthetic-private-response') for _ in range(source.LISTING_ATTEMPTS)]
        with patch.object(source, 'request', side_effect=[first] + failures) as request, \
             patch.object(source.time, 'sleep'), contextlib.redirect_stdout(log):
            with self.assertRaisesRegex(ValueError, 'Bulk listing page 2 failed.*invalid_xml') as error:
                next(source.archives())
        self.assertEqual(request.call_count, 1 + source.LISTING_ATTEMPTS)
        self.assertNotIn('synthetic-private-response', str(error.exception) + log.getvalue())

    def test_length_mismatch_and_unexpected_status_retry(self):
        payload = listing()
        data, request, sleep, log = self.get_archives([
            Response(payload, length=len(payload) + 1), Response(payload, status=206), Response(payload)])
        self.assertEqual(len(data), 1)
        self.assertEqual(request.call_count, 3)
        self.assertIn('incomplete_or_oversized_response', log)
        self.assertIn('unexpected_status', log)

    def test_invalid_page_metadata_fails_closed(self):
        cases = [
            (listing(truncated=None), 'missing_or_duplicate_metadata'),
            (listing(truncated='garbage'), 'invalid_truncation_flag'),
            (listing(prefix='wrong/'), 'listing_query_mismatch'),
            (listing(marker='wrong'), 'listing_query_mismatch'),
            (listing(max_keys='0'), 'invalid_page_size'),
            (listing(keys=()), 'invalid_page_size'),
            (listing(keys=(B, A)), 'unordered_or_duplicate_key'),
            (listing(keys=(A, A)), 'unordered_or_duplicate_key'),
            (listing(keys=('other/a.zip',)), 'unordered_or_duplicate_key'),
            (listing(keys=(None,)), 'missing_or_duplicate_metadata'),
            (listing(etag=None), 'missing_or_duplicate_metadata'),
            (listing(etag=''), 'invalid_archive_metadata'),
            (listing(size='bad'), 'invalid_archive_metadata'),
            (listing(size='0'), 'invalid_archive_metadata'),
            (listing(modified='2026-12-01'), 'invalid_archive_timestamp'),
            (listing(truncated='true', keys=(B,), cursor=A), 'listing_cursor_did_not_advance'),
            (listing(cursor=B), 'unexpected_terminal_cursor'),
            (listing().replace(b'</ListBucketResult>',
                               b'<CommonPrefixes><Prefix>other</Prefix></CommonPrefixes></ListBucketResult>'),
             'unexpected_grouped_prefix'),
            (listing().replace(b'<MaxKeys>', b'<IsTruncated>false</IsTruncated><MaxKeys>'),
             'missing_or_duplicate_metadata'),
            (b'<Error>synthetic-private-response</Error>', 'unexpected_xml_root'),
            (b'<!DOCTYPE x><x/>', 'unexpected_xml_declaration'),
        ]
        for body, reason in cases:
            with self.subTest(reason=reason):
                with patch.object(source, 'request',
                                  side_effect=[Response(body) for _ in range(source.LISTING_ATTEMPTS)]), \
                     patch.object(source.time, 'sleep'), contextlib.redirect_stdout(io.StringIO()):
                    with self.assertRaisesRegex(ValueError, reason):
                        next(source.archives())

    def test_duplicate_across_pages_refused_before_any_yield(self):
        first = Response(listing((A, B), truncated='true'))
        # When NextMarker is omitted, the final key is the documented fallback.
        # The next page must echo B and list only greater keys.
        duplicate = listing((B, C), marker=B)
        with patch.object(source, 'request',
                          side_effect=[first] + [Response(duplicate) for _ in range(source.LISTING_ATTEMPTS)]), \
             patch.object(source.time, 'sleep'), contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(ValueError, 'unordered_or_duplicate_key'):
                next(source.archives())

    def test_nonzip_catalog_never_empty_success(self):
        with patch.object(source, 'request', return_value=Response(listing((P + 'note.txt',)))):
            with self.assertRaisesRegex(ValueError, 'Empty Bolagsverket archive listing'):
                next(source.archives())

    def test_page_limit_never_yields_prefix(self):
        with patch.object(source, 'LISTING_MAX_PAGES', 1), \
             patch.object(source, 'request', return_value=Response(listing(truncated='true'))):
            with self.assertRaisesRegex(ValueError, 'page limit exceeded'):
                next(source.archives())

    def test_html_access_restriction_stops_without_retries_or_leaking_body(self):
        body=b'<html>Access denied: synthetic-support-id</html>'
        with patch.object(source,'request',return_value=Response(body,media='text/html')) as request, \
             patch.object(source.time,'sleep') as sleep, contextlib.redirect_stdout(io.StringIO()) as log:
            with self.assertRaisesRegex(source.ListingAccessBlocked,'access restriction'):
                next(source.archives())
        request.assert_called_once()
        sleep.assert_not_called()
        self.assertNotIn('synthetic-support-id',log.getvalue())

    def test_generic_mime_accepted_only_for_valid_s3_xml(self):
        for media in ('text/plain','application/octet-stream'):
            data, _, _, _=self.get_archives([Response(listing(),media=media)])
            self.assertEqual([x['key'] for x in data],[A])

    def test_import_never_catalogs_when_second_page_fails(self):
        first = Response(listing((A,), truncated='true'))
        failures = [Response(b'<bad') for _ in range(source.LISTING_ATTEMPTS)]
        with patch.object(import_accounts, 'scope', return_value=[{'org_nr': '0000000000',
                                                                   'je_id': 'synthetic'}]), \
             patch.object(import_accounts.api, 'call') as call, \
             patch.object(import_accounts, 'scan') as scan, \
             patch.object(import_accounts, 'import_one') as import_one, \
             patch.object(source, 'request', side_effect=[first] + failures), \
             patch.object(source.time, 'sleep'), patch.object(sys, 'argv', ['import_accounts']), \
             contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaisesRegex(ValueError, 'Bulk listing page 2 failed'):
                import_accounts.main()
        call.assert_not_called()
        scan.assert_not_called()
        import_one.assert_not_called()


if __name__ == '__main__':
    unittest.main()
