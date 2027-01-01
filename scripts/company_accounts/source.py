"""Bolagsverket's public bulk listing and verified HTTP Range ZIP access.

No credentials, third party mirrors or complete bulk downloads are required.
The listing's ETag is pinned with If-Match throughout a ZIP read.
"""
import http.client
import io
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime

ROOT = 'https://vardefulla-datamangder.bolagsverket.se/arsredovisningar-bulkfiler'


def request(url, headers=None):
    for attempt in range(6):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=headers or {}), timeout=90)
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503, 504):
                raise
            retry = exc.headers.get('Retry-After', '') if exc.headers else ''
            delay = min(60, int(retry)) if retry.isdigit() else 2 ** attempt
        except (TimeoutError, OSError):
            delay = 2 ** attempt
        if attempt == 5:
            raise RuntimeError('Source unavailable after six attempts')
        time.sleep(delay)


# Bound metadata reads independently of HTTP Range downloads. The current list
# contains about 1,500 archives over two pages; caps leave ample room for growth.
LISTING_PREFIX = 'arsredovisningar/'
LISTING_DELIMITER = '\\'
LISTING_NS = '{http://s3.amazonaws.com/doc/2006-03-01/}'
LISTING_MAX_BYTES = 8_000_000
LISTING_ATTEMPTS = 4
LISTING_MAX_PAGES = 1000


class InvalidListing(ValueError):
    """Fixed diagnostic codes only; never includes source response content."""


class ListingAccessBlocked(ValueError):
    """Stop on an explicit access restriction or human-verification response."""


def _reject_non_xml(body, media_type):
    # Classify only a bounded prefix. Do not retain or print an error page,
    # support ID, challenge token or other response content.
    prefix = body[:8192].lower()
    if media_type == 'text/html' or prefix.lstrip().startswith((b'<!doctype html', b'<html')):
        if any(marker in prefix for marker in (b'captcha', b'human visitor', b'human verification', b'access denied', b'request blocked', b'bot challenge')):
            raise ListingAccessBlocked('Bulk listing returned an access restriction; contact supplier')
        if any(marker in prefix for marker in (b'maintenance', b'underh\xc3\xa5ll', b'service unavailable')):
            raise InvalidListing('html_maintenance_or_unavailable')
        raise InvalidListing('unexpected_html_response')
    if media_type not in ('application/xml','text/xml','text/plain','application/octet-stream'):
        raise InvalidListing('unexpected_content_type')


def _listing_field(node, name, optional=False):
    elements = node.findall(LISTING_NS + name)
    if optional and not elements:
        return None
    if len(elements) != 1 or len(elements[0]):
        raise InvalidListing('missing_or_duplicate_metadata')
    return elements[0].text or ''


def _listing_page(url, marker):
    with request(url, {'Accept': 'application/xml, text/xml;q=0.9',
                       'Accept-Encoding': 'identity'}) as response:
        if response.status != 200:
            raise InvalidListing('unexpected_status')
        media_type = response.headers.get('Content-Type', '').split(';', 1)[0].strip().lower()
        declared = response.headers.get('Content-Length')
        if declared is not None and (not declared.isascii() or not declared.isdigit()
                                     or len(declared) > 10 or int(declared) > LISTING_MAX_BYTES):
            raise InvalidListing('invalid_content_length')
        body = response.read(LISTING_MAX_BYTES + 1)
    if len(body) > LISTING_MAX_BYTES or (declared is not None and len(body) != int(declared)):
        raise InvalidListing('incomplete_or_oversized_response')
    _reject_non_xml(body, media_type)
    if b'<!DOCTYPE' in body or b'<!ENTITY' in body:
        raise InvalidListing('unexpected_xml_declaration')
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        raise InvalidListing('invalid_xml') from None
    if root.tag != LISTING_NS + 'ListBucketResult':
        raise InvalidListing('unexpected_xml_root')
    if (_listing_field(root, 'Prefix') != LISTING_PREFIX
            or _listing_field(root, 'Delimiter') != LISTING_DELIMITER
            or _listing_field(root, 'Marker') != (marker or '')):
        raise InvalidListing('listing_query_mismatch')
    truncated = _listing_field(root, 'IsTruncated')
    if truncated not in ('true', 'false'):
        raise InvalidListing('invalid_truncation_flag')
    max_keys = _listing_field(root, 'MaxKeys')
    rows = root.findall(LISTING_NS + 'Contents')
    if (not max_keys.isascii() or not max_keys.isdigit() or len(max_keys) > 5
            or not 0 < len(rows) <= int(max_keys)):
        raise InvalidListing('invalid_page_size')
    # A grouped prefix would hide objects; our delimiter is deliberately not '/'.
    if root.findall(LISTING_NS + 'CommonPrefixes'):
        raise InvalidListing('unexpected_grouped_prefix')
    page = []
    previous_key = marker or ''
    for row in rows:
        key = _listing_field(row, 'Key')
        if (not key.startswith(LISTING_PREFIX) or key <= previous_key
                or any(ord(char) < 32 for char in key)):
            raise InvalidListing('unordered_or_duplicate_key')
        previous_key = key
        if key.endswith('.zip'):
            etag = _listing_field(row, 'ETag')
            size = _listing_field(row, 'Size')
            modified = _listing_field(row, 'LastModified')
            if (not etag or any(char.isspace() or ord(char) < 32 for char in etag)
                    or not size.isascii() or not size.isdigit() or len(size) > 19 or int(size) <= 0):
                raise InvalidListing('invalid_archive_metadata')
            try:
                if datetime.fromisoformat(modified.replace('Z', '+00:00')).tzinfo is None:
                    raise ValueError()
            except ValueError:
                raise InvalidListing('invalid_archive_timestamp') from None
            page.append(dict(key=key, etag=etag, size=int(size), modified=modified))
    next_marker = _listing_field(root, 'NextMarker', optional=True)
    if truncated == 'true':
        next_marker = next_marker or previous_key
        # The supplier may provide an explicit cursor differing from its last
        # key. Preserve it exactly; don't replace it with a guessed ZIP name.
        if (next_marker < previous_key or (marker is not None and next_marker <= marker)
                or not next_marker.startswith(LISTING_PREFIX)):
            raise InvalidListing('listing_cursor_did_not_advance')
    elif next_marker:
        raise InvalidListing('unexpected_terminal_cursor')
    return page, next_marker if truncated == 'true' else None


def _read_listing_page(marker, page_number):
    query = {'prefix': LISTING_PREFIX, 'delimiter': LISTING_DELIMITER}
    if marker:
        query['marker'] = marker
    url = ROOT + '?' + urllib.parse.urlencode(query)
    for attempt in range(LISTING_ATTEMPTS):
        try:
            return _listing_page(url, marker)
        except InvalidListing as error:
            reason = str(error)
        except urllib.error.HTTPError:
            # request() already retries transient HTTP statuses.
            raise
        except (http.client.IncompleteRead, OSError):
            reason = 'incomplete_or_failed_read'
        if attempt + 1 == LISTING_ATTEMPTS:
            raise ValueError(
                f'Bulk listing page {page_number} failed after {LISTING_ATTEMPTS} attempts: {reason}'
            ) from None
        print(f'Bulk listing page {page_number}: {reason}; retry {attempt + 1}/{LISTING_ATTEMPTS - 1}',
              flush=True)
        time.sleep(2 ** attempt)


def archives():
    # Keep every validated page in memory until a validated terminal page.
    # No caller can consume a partial catalog or checkpoint it as complete.
    listing = []
    marker = None
    for page_number in range(1, LISTING_MAX_PAGES + 1):
        page, marker = _read_listing_page(marker, page_number)
        listing.extend(page)
        if marker is None:
            if not listing:
                raise ValueError('Empty Bolagsverket archive listing')
            yield from listing
            return
    raise ValueError('Bulk listing page limit exceeded')


class RangeReader(io.RawIOBase):
    """Seekable read-only remote object; holds at most one 128 KiB block."""
    def __init__(self, archive):
        self.url = ROOT + '/' + urllib.parse.quote(archive['key'], safe='/')
        self.size = archive['size']
        self.etag = archive['etag']
        self.position = 0
        self.cached_start = -1
        self.cached = b''
        self.bytes_downloaded = 0

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        target = offset if whence == 0 else self.position + offset if whence == 1 else self.size + offset
        if target < 0:
            raise ValueError('Negative seek')
        self.position = target
        return target

    def read(self, size=-1):
        size = self.size - self.position if size < 0 else min(size, self.size - self.position)
        if size <= 0:
            return b''
        if self.cached_start <= self.position and self.position + size <= self.cached_start + len(self.cached):
            offset = self.position - self.cached_start
            self.position += size
            return self.cached[offset:offset + size]
        start = self.position
        end = min(self.size - 1, start + max(size, 131072) - 1)
        with request(self.url, {'Range': f'bytes={start}-{end}', 'If-Match': self.etag,
                                'Accept-Encoding': 'identity'}) as response:
            if response.status != 206 or response.headers.get('Content-Range') != f'bytes {start}-{end}/{self.size}':
                raise ValueError('Server did not honor HTTP Range; refusing full bulk download')
            data = response.read(end - start + 2)
        if len(data) != end - start + 1:
            raise ValueError('Incomplete or oversized range response')
        self.bytes_downloaded += len(data)
        self.cached_start, self.cached = start, data[:131072]
        self.position += size
        return data[:size]


def open_archive(archive):
    reader = RangeReader(archive)
    return reader, zipfile.ZipFile(reader)
