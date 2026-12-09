"""Find organization-level contact signals in a reviewed input stream."""
import argparse
from collections import Counter, defaultdict
from datetime import date
from itertools import combinations
import json
import re
import sys
import unicodedata
from urllib.parse import urlsplit

from .identifiers import legal_org_number

ROLE_MAILBOXES = frozenset({
    'admin', 'bokning', 'ekonomi', 'faktura', 'info', 'kontakt', 'kundservice',
    'office', 'order', 'reception', 'sales', 'service', 'support',
})
SHARED_HOSTS = frozenset({
    'facebook.com', 'instagram.com', 'linkedin.com', 'wordpress.com',
    'gmail.com', 'googlemail.com', 'hotmail.com', 'hotmail.se', 'icloud.com',
    'live.com', 'live.se', 'outlook.com', 'proton.me', 'telia.com', 'yahoo.com',
    'yahoo.se',
})
MAX_ENTITIES_PER_VALUE = 20


def domain(value):
    """Match the exact hostname, allowing only the conventional www alias."""
    try:
        labels = value.strip().rstrip('.').casefold().encode('idna').decode('ascii').split('.')
    except UnicodeError:
        return None
    if labels[0] == 'www':
        labels = labels[1:]
    if (len(labels) < 2 or not labels[-1][0:1].isalpha() or
            not all(re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', label) for label in labels)):
        return None
    normalized = '.'.join(labels)
    return normalized if normalized not in SHARED_HOSTS else None


def signal_keys(kind, value):
    if kind == 'role_email' and isinstance(value, str):
        mailbox, separator, host = value.strip().partition('@')
        host = domain(host)
        if separator and mailbox.casefold() in ROLE_MAILBOXES and host:
            yield 'shared_role_email', (mailbox.casefold(), host)
            yield 'shared_domain', host
    elif kind == 'website' and isinstance(value, str):
        try:
            url = urlsplit(value if '://' in value else 'https://' + value)
            host = domain(url.hostname or '')
            if url.scheme in ('http', 'https') and host and not url.username and not url.password:
                yield 'shared_domain', host
        except ValueError:
            return
    elif kind == 'switchboard' and isinstance(value, str):
        cleaned = re.sub(r'[\s().-]', '', value)
        if cleaned.startswith(('0046', '+46')):
            cleaned = '0' + cleaned.removeprefix('0046').removeprefix('+46').removeprefix('0')
        if re.fullmatch(r'0[1-9][0-9]{5,8}', cleaned):
            yield 'shared_switchboard', '+46' + cleaned[1:]
    elif kind == 'business_address' and isinstance(value, dict):
        street = value.get('street')
        postal = value.get('postcode')
        if not isinstance(street, str) or not isinstance(postal, str) or value.get('country') != 'SE':
            return
        street = ' '.join(unicodedata.normalize('NFKC', street).casefold().split())
        postal = ''.join(postal.split())
        if (re.fullmatch(r'[0-9]{5}', postal) and re.search(r'\b[0-9]+[a-z]?$', street)
                and not re.search(r'\bc\s*/\s*o\b|\bbox\b', street)):
            yield 'shared_business_address', (street, postal)


def find_signals(records):
    buckets = defaultdict(lambda: defaultdict(set))
    companies = set()
    observed = defaultdict(set)
    counts = Counter()
    for record in records:
        counts['input_rows'] += 1
        identifier = legal_org_number(record.get('org_number'))
        kind = record.get('kind')
        if not identifier or record.get('verified_organization_contact') is not True:
            counts['unverified_or_not_legal_entity'] += 1
            continue
        companies.add(identifier)
        reference, timestamp = record.get('source_reference'), record.get('observed_on')
        try:
            valid_date = isinstance(timestamp, str) and date.fromisoformat(timestamp).isoformat() == timestamp
            source_url = urlsplit(reference) if isinstance(reference, str) else None
            valid_source = (source_url and source_url.scheme == 'https' and source_url.hostname and
                            not source_url.username and not source_url.password and not source_url.query)
        except ValueError:
            valid_date = valid_source = False
        if not (valid_date and valid_source):
            counts['missing_valid_provenance'] += 1
            continue
        keys = list(signal_keys(kind, record.get('value')))
        if not keys:
            counts['no_usable_value'] += 1
            continue
        for signal, value in keys:
            observed[signal].add(identifier)
            buckets[signal, value][identifier].add((reference, timestamp, kind))

    edges = defaultdict(set)
    for (signal, _), members in buckets.items():
        if len(members) > MAX_ENTITIES_PER_VALUE:
            counts['high_frequency_values'] += 1
            continue
        for left, right in combinations(sorted(members), 2):
            edges[left, right, signal].update(
                (identifier, reference, observed_on, kind) for identifier in (left, right)
                for reference, observed_on, kind in members[identifier]
            )
    return {
        'input': dict(counts),
        'reviewed_legal_entities': len(companies),
        'usable_entities_by_signal': {signal: len(ids) for signal, ids in sorted(observed.items())},
        'signals': [
            {'companies': [left, right], 'kind': kind, 'status': 'shared_contact_observation',
             'observation_days': sorted({observed_on for _, _, observed_on, _ in sources}),
             'sources': [{'org_number': identifier, 'source_reference': reference,
                          'observed_on': observed_on, 'source_field': field}
                         for identifier, reference, observed_on, field in sorted(sources)]}
            for (left, right, kind), sources in sorted(edges.items())
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    result = find_signals(json.loads(line) for line in sys.stdin if line.strip())
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
