"""Source-bound financial and corporate facts, kept separate from core accounts."""
from collections import Counter, defaultdict
from decimal import Decimal
import re

from .identifiers import legal_org_number

EXTRA_METRICS = {
    'ResultatEfterFinansiellaPoster': ('profit_after_financial_items', 'duration'),
    'KortfristigaSkulder': ('short_term_liabilities', 'instant'),
    'LangfristigaSkulder': ('long_term_liabilities', 'instant'),
    'Personalkostnader': ('staff_costs', 'duration'),
    'ForslagDispositionUtdelning': ('proposed_dividend', 'instant'),
}
RELATIONS = {
    'UppgiftNarmasteModerforetagTuple': ('reported_nearest_parent', 'gaap-ext'),
    'UppgiftModerforetagTuple': ('reported_parent_unspecified', 'gaap-ext'),
    'InnehavAndelarKoncernforetagInklusiveUppgiftForetagTuple': ('reported_group_holding', 'gaap-ext'),
    'KoncernforetagUppgifterDotterforetagenTuple': ('reported_subsidiary', 'gen-base'),
}
RELATION_FIELDS = {
    'Organisationsnummer': ('other_org_number', 'cd-base'),
    'ModerforetagTypList': ('reported_parent_type', 'gen-base'),
    'KoncernforetagUppgifterDotterforetagenOrganisationsnummer': ('other_org_number', 'gen-base'),
    'InnehavAndelarKoncernforetagKapitalandel': ('capital_share_fraction', 'gen-base'),
    'InnehavAndelarKoncernforetagRostrattsandel': ('voting_share_fraction', 'gen-base'),
}
EXT_TAXONOMY = re.compile(
    r'https?://www\.taxonomier\.se/se/fr/(?:(gen-base|cd-base|mem-base)|gaap/(gaap-ext))/[0-9]{4}-[0-9]{2}-[0-9]{2}'
)
PARENT_TYPES = {
    'ForetagTypModerforetagMember': 'reported_parent',
    'ForetagTypModerforetagIStorstaKoncernenMember': 'reported_parent_largest_group',
}
PURE = '{http://www.xbrl.org/2003/instance}pure'
NIL = '{http://www.w3.org/2001/XMLSchema-instance}nil'


def taxonomy_family(namespace):
    match = EXT_TAXONOMY.fullmatch(namespace)
    return (match[1] or match[2]) if match else None


def current_context(context, period_start, period_end):
    return (context and context['end'] == period_end and
            context['scope'] in ('company', 'group') and
            (context['kind'] == 'instant' or context['start'] == period_start))


def extract(facts, expanded, contexts, units, org, period_start, period_end, currency, group_declared):
    # The existing parser defines context, transform and rounding semantics.
    from .ixbrl import METRICS, consistent_duplicate, fact_text, local, numeric

    amounts = defaultdict(list)
    tuple_types = {}
    tuple_counts = Counter()
    members = defaultdict(list)
    quality = Counter()
    for fact in facts:
        namespace, name = expanded(fact.get('name', ''), fact)
        family = taxonomy_family(namespace)
        kind = local(fact.tag)
        tuple_id = fact.get('tupleID')
        if kind == 'tuple' and tuple_id:
            tuple_counts[tuple_id] += 1
            if name in RELATIONS and family == RELATIONS[name][1]:
                tuple_types[tuple_id] = (RELATIONS[name][0], f'{{{namespace}}}{name}')
        ref = fact.get('tupleRef')
        if ref and name in RELATION_FIELDS and family == RELATION_FIELDS[name][1]:
            members[ref].append((fact, name, namespace))
        metric = EXTRA_METRICS.get(name)
        context = contexts.get(fact.get('contextRef'))
        if metric is None and context and context['scope'] == 'group':
            metric = METRICS.get(name)
        if not (metric and kind == 'nonFraction' and family == 'gen-base' and not ref
                and not fact.get('tupleID')
                and current_context(context, period_start, period_end) and metric[1] == context['kind']):
            continue
        if context['scope'] == 'group' and not group_declared:
            continue
        unit = units.get(fact.get('unitRef'))
        valid_unit = unit == ('currency', currency) if metric[0] != 'average_employees' else (
            unit is not None and unit[0] != 'currency' and local(unit[1]) in
            ('AntalAnstallda', 'MedelantaletAnstallda', 'pure'))
        if not valid_unit:
            quality['financial_invalid_unit'] += 1
            continue
        try:
            value = numeric(fact)
        except (ValueError, ArithmeticError):
            quality['financial_invalid_number'] += 1
            continue
        if value is not None:
            amounts[context['scope'], metric[0]].append({
                'value': format(value, 'f'), 'context': fact.get('contextRef'),
                'concept': f'{{{namespace}}}{name}', 'unit': unit[1],
                'scale': int(fact.get('scale', '0')), 'decimals': fact.get('decimals'),
            })

    finance = {'company': {}, 'group': {}}
    for (scope, metric), rows in sorted(amounts.items()):
        values = {Decimal(row['value']) for row in rows}
        if len(values) == 1:
            value = rows[0]['value']
            status = 'reported'
        else:
            value = consistent_duplicate(rows)
            status = 'rounded_duplicates' if value is not None else 'conflicting_facts'
        finance[scope][metric] = {'value': value, 'status': status, 'facts': rows}

    relations = []
    for ref, (kind, concept) in sorted(tuple_types.items()):
        if tuple_counts[ref] != 1:
            quality['duplicate_tuple_id'] += 1
            continue
        fields = defaultdict(list)
        for fact, name, namespace in members[ref]:
            context = contexts.get(fact.get('contextRef'))
            if not current_context(context, period_start, period_end) or fact.get(NIL) in ('true', '1'):
                continue
            if context['scope'] == 'group' and not group_declared:
                continue
            target = RELATION_FIELDS[name][0]
            evidence = {'concept': f'{{{namespace}}}{name}', 'context': fact.get('contextRef'),
                        'scope': context['scope']}
            if target == 'other_org_number' and local(fact.tag) == 'nonNumeric' and not fact.get('continuedAt'):
                # Only legal-entity identifiers are exported, never names or free text.
                other_org = legal_org_number(fact_text(fact))
                if other_org and other_org != org:
                    fields[target].append((other_org, evidence))
            elif target == 'reported_parent_type' and kind == 'reported_parent_unspecified':
                enum_ns, enum = expanded(fact_text(fact).strip(), fact)
                if taxonomy_family(enum_ns) == 'mem-base' and enum in PARENT_TYPES:
                    fields[target].append((PARENT_TYPES[enum], evidence))
            elif target in ('capital_share_fraction', 'voting_share_fraction') and local(fact.tag) == 'nonFraction':
                unit = units.get(fact.get('unitRef'))
                try:
                    value = numeric(fact) if unit == ('other', PURE) else None
                except (ValueError, ArithmeticError):
                    value = None
                if value is not None and 0 <= value <= 1:
                    evidence.update(unit=PURE, scale=int(fact.get('scale', '0')), decimals=fact.get('decimals'))
                    fields[target].append((value, evidence))
                else:
                    quality['invalid_share_fact'] += 1
        identifiers = {value for value, _ in fields['other_org_number']}
        if len(identifiers) != 1:
            quality['no_unique_legal_entity_in_tuple'] += 1
            continue
        other_org, evidence = fields['other_org_number'][0]
        parent_type = {value for value, source in fields['reported_parent_type'] if source['scope'] == evidence['scope']}
        if len(parent_type) == 1:
            kind = next(iter(parent_type))
        elif len(parent_type) > 1:
            quality['conflicting_parent_types'] += 1
        shares = {}
        for target in ('capital_share_fraction', 'voting_share_fraction'):
            matches = [(value, source) for value, source in fields[target]
                       if source['scope'] == evidence['scope']]
            values = {value for value, _ in matches}
            if len(values) == 1:
                shares[target] = {'value': format(matches[0][0], 'f'), 'facts': [source for _, source in matches]}
            elif len(values) > 1:
                quality['conflicting_share_facts'] += 1
        relations.append({'kind': kind, 'other_org_number': other_org, 'status': 'reported',
                          'scope': evidence['scope'], 'tuple_concept': concept, 'tuple_ref': ref,
                          'identifier_fact': evidence, 'parent_type_facts': [source for _, source in fields['reported_parent_type']],
                          'shares': shares})
    return {'version': 1, 'financial': finance, 'relations': relations,
            'quality': dict(sorted(quality.items()))}
