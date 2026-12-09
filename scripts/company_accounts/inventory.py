"""Count observed iXBRL concepts without exporting fact values or company IDs."""
import argparse
import hashlib
import io
import json
import re
import sys
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile
from itertools import zip_longest

from . import api
from .import_accounts import MEMBER, read_package, scope
from .ixbrl import IX, TAXONOMY, XBRLI, parse, xml_document
from .source import ROOT, archives, request

INLINE_FACTS = {
    f'{{{namespace}}}{kind}'
    for namespace in IX
    for kind in ('nonNumeric', 'nonFraction', 'fraction', 'tuple')
}
NIL = '{http://www.w3.org/2001/XMLSchema-instance}nil'

STANDARD_QNAME_NAMESPACE = re.compile(
    r'https?://www\.(?:taxonomier\.se/se/fr/(?:cd-base|gen-base|mem-base|misc-base|gaap/gaap-ext)'
    r'|bolagsverket\.se/se/fr/comp-base|far\.se/se/fr/ar/base)/[0-9]{4}-[0-9]{2}-[0-9]{2}'
)


def aggregate_for_shared_output(result):
    for row in result['concepts']:
        namespace, name = row['namespace'], row['concept']
        if not (STANDARD_QNAME_NAMESPACE.fullmatch(namespace) and re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,150}', name)):
            # An extension QName can contain customer-specific or company-specific strings.
            row['namespace'] = None
            row['concept'] = hashlib.sha256(f'{namespace}\0{name}'.encode()).hexdigest()
    return result


def document_concepts(data, period_end):
    root, expanded = xml_document(data)
    context_end = {
        e.get('id'): e.findtext(f'.//{{{XBRLI}}}endDate') or e.findtext(f'.//{{{XBRLI}}}instant')
        for e in root.iter(f'{{{XBRLI}}}context')
    }
    concepts = defaultdict(Counter)
    for element in root.iter():
        if element.tag not in INLINE_FACTS or not element.get('name'):
            continue
        namespace, name = expanded(element.get('name'), element)
        if not namespace:
            raise ValueError('Unresolved fact namespace')
        counts = concepts[namespace, name]
        counts['facts'] += 1
        counts[element.tag.split('}', 1)[1]] += 1
        if element.get(NIL) in ('true', '1'):
            counts['nil_facts'] += 1
        elif context_end.get(element.get('contextRef')) == period_end:
            counts['period_end_non_nil_facts'] += 1
    return concepts


class Inventory:
    def __init__(self):
        self.totals = Counter()
        self.concepts = defaultdict(Counter)

    def add_archive(self, archive):
        for member in archive.infolist():
            match = MEMBER.fullmatch(member.filename)
            if not match:
                self.totals['other_archive_entries'] += 1
                continue
            self.totals['report_packages'] += 1
            if member.file_size > 40_000_000:
                self.totals['unreadable_packages'] += 1
                continue
            try:
                self.add_package(archive.read(member), match[2])
            except (zipfile.BadZipFile, NotImplementedError):
                self.totals['unreadable_packages'] += 1

    def add_package(self, data, period_end):
        with zipfile.ZipFile(io.BytesIO(data)) as package:
            documents = [e for e in package.infolist() if e.filename.lower().endswith(('.xhtml', '.html'))]
            if sum(e.file_size for e in documents) > 100_000_000:
                raise zipfile.BadZipFile('Package exceeds document size budget')
            in_package = set()
            current_in_package = set()
            financial_in_package = set()
            financial_package = False
            for document in documents:
                self.totals['html_documents'] += 1
                if document.file_size > 40_000_000:
                    self.totals['unreadable_documents'] += 1
                    continue
                try:
                    concepts = document_concepts(package.read(document), period_end)
                except (ValueError, ET.ParseError, zipfile.BadZipFile, NotImplementedError):
                    self.totals['unreadable_documents'] += 1
                    continue
                if not concepts:
                    self.totals['documents_without_inline_facts'] += 1
                    continue
                self.totals['inline_documents'] += 1
                in_package.update(concepts)
                # Financial statements are recognized independently of the strict
                # parser so legacy/unsupported scopes remain in this denominator.
                financial = any(TAXONOMY.fullmatch(ns) and '/gen-base/' in ns
                                and name in ('Tillgangar', 'EgetKapital', 'AretsResultat')
                                and counts['period_end_non_nil_facts']
                                for (ns, name), counts in concepts.items())
                if financial:
                    self.totals['identified_financial_documents'] += 1
                    financial_package = True
                    financial_in_package.update(concepts)
                for key, counts in concepts.items():
                    row = self.concepts[key]
                    row.update(counts)
                    row['documents'] += 1
                    if counts['period_end_non_nil_facts']:
                        current_in_package.add(key)
            self.totals['packages_with_inline_facts'] += bool(in_package)
            self.totals['packages_with_identified_financial_document'] += financial_package
            for key in in_package:
                self.concepts[key]['packages'] += 1
            for key in current_in_package:
                self.concepts[key]['period_end_non_nil_packages'] += 1
            for key in financial_in_package:
                self.concepts[key]['financial_document_packages'] += 1

    def result(self):
        concepts = [
            {'namespace': namespace, 'concept': name, **dict(sorted(counts.items()))}
            for (namespace, name), counts in sorted(self.concepts.items())
        ]
        return {'totals': dict(sorted(self.totals.items())), 'concepts': concepts}


def production_snapshot():
    state_before = api.call('state')['sync']
    active = {row['je_id']: row['org_nr'] for row in scope()}
    rows = []
    after = None
    while True:
        batch = api.call('inventory-candidates', **({'after': after} if after else {}))
        if not batch:
            break
        if after is not None and batch[0]['je_id'] <= after:
            raise ValueError('Inventory cursor did not advance')
        rows.extend(row for row in batch if row['je_id'] in active)
        after = batch[-1]['je_id']
    if not state_before or api.call('state')['sync'] != state_before:
        raise ValueError('AFR publication changed during the inventory')
    return state_before, active, rows


def production_inventory(inventory):
    for attempt in range(31):
        candidates = api.call('inventory-candidates')
        if candidates and 'archive_key' in candidates[0]:
            break
        if attempt == 30:
            raise ValueError('Inventory endpoint did not expose versioned source references')
        time.sleep(10)
    state, active, rows = production_snapshot()
    stored = [row for row in rows if row['package_sha256']]
    if not stored:
        raise ValueError('Production snapshot has no stored source packages')
    # Never export package bytes, identifiers, signed URLs or per-company outcomes.
    def fetch(row):
        try:
            return read_package(row, prefer_original=True), row['period_end'], active[row['je_id']]
        except (RuntimeError, ValueError, OSError):
            try:
                return read_package(row), row['period_end'], active[row['je_id']]
            except (RuntimeError, ValueError, OSError):
                return None, row['period_end'], None

    archives = defaultdict(list)
    for row in stored:
        archives[row['archive_key']].append(row)
    queues = list(archives.values())
    ordered = []
    for offset in range(0, len(queues), 12):
        ordered.extend(row for peers in zip_longest(*queues[offset:offset+12]) for row in peers if row)
    coverage = Counter()
    with ThreadPoolExecutor(max_workers=12) as pool:
        # Keep only a bounded window of package contents in memory.
        for start in range(0, len(stored), 16):
            if start % 512 == 0:
                print(f'Inventory progress: {start}/{len(stored)} packages.', file=sys.stderr, flush=True)
            for package, period_end, org in pool.map(fetch, ordered[start:start + 16]):
                inventory.totals['report_packages'] += 1
                if package is None:
                    inventory.totals['unavailable_packages'] += 1
                    continue
                try:
                    inventory.add_package(package, period_end)
                    counts = set()
                    with zipfile.ZipFile(io.BytesIO(package)) as z:
                        for info in z.infolist():
                            if info.file_size > 40_000_000 or not info.filename.lower().endswith(('.html', '.xhtml')):
                                continue
                            try:
                                result = parse(z.read(info), org, period_end)
                            except (ValueError, ET.ParseError, ArithmeticError):
                                continue
                            counts.add('accepted')
                            extension = result['provenance']['_extensions']
                            for company_scope, metrics in extension['financial'].items():
                                counts.update(company_scope + ':' + name for name, fact in metrics.items()
                                              if fact['value'] is not None)
                            for link in extension['relations']:
                                counts.add('relation:' + link['kind'])
                                counts.update('share:' + name for name in link['shares'])
                    coverage.update(counts)
                except (zipfile.BadZipFile, NotImplementedError):
                    inventory.totals['unreadable_packages'] += 1
            if start == 48 and inventory.totals['unavailable_packages'] == 64:
                raise ValueError('The first 64 source packages could not be verified using either source')
    if inventory.totals['unavailable_packages'] == len(stored):
        raise ValueError('No frozen source packages could be independently verified')
    return {
        'afr_source_date': state['source_date'],
        'parser_v4_coverage': dict(sorted(coverage.items())),
        'scope_entities': len(active),
        'scope_entities_without_candidate': len(active) - len(rows),
        'candidate_status': dict(Counter(row['status'] for row in rows)),
        'candidates_without_stored_package': len(rows) - len(stored),
        'snapshot_sha256': hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--archive', nargs='+', help='Official archive keys')
    source.add_argument('--local-archive', nargs='+', type=Path, help='Previously downloaded official ZIPs')
    source.add_argument('--production-bulk', action='store_true', help='Inventory protected latest bulk packages in the current AFR scope')
    args = parser.parse_args()
    inventory = Inventory()
    if args.production_bulk:
        sources = [production_inventory(inventory)]
    elif args.archive:
        wanted = set(args.archive)
        indexed = {a['key']: a for a in archives() if a['key'] in wanted}
        if indexed.keys() != wanted:
            parser.error('One or more archive keys are absent from the source catalog')
        sources = []
        for key, archive in sorted(indexed.items()):
            with request(ROOT + '/' + key, {'If-Match': archive['etag']}) as response:
                data = response.read(archive['size'] + 1)
            if len(data) != archive['size']:
                raise ValueError('Archive size does not match pinned catalog')
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                inventory.add_archive(z)
            sources.append({**archive, 'sha256': hashlib.sha256(data).hexdigest()})
    else:
        sources = []
        digests = set()
        for path in sorted(args.local_archive):
            with path.open('rb') as raw:
                digest = hashlib.file_digest(raw, 'sha256').hexdigest()
                if digest in digests:
                    continue
                digests.add(digest)
                with zipfile.ZipFile(raw) as z:
                    inventory.add_archive(z)
            sources.append({'file': path.name, 'sha256': digest})
    result = inventory.result()
    if args.production_bulk:
        result = aggregate_for_shared_output(result)
    result.update(sources=sources, observed_at=datetime.now(timezone.utc).isoformat())
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
