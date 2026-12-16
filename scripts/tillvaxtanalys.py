"""Tillväxtanalys, konkurser. Kör från reporoten med Python 3.13."""
import gzip
import hashlib
import json
import math
import os
from http.client import HTTPSConnection, HTTPException
import time
from collections import Counter
from pathlib import Path
from urllib.parse import quote

BASE = 'https://statistik.tillvaxtanalys.se/PxWeb/api/v1/sv/Tillväxtanalys statistikdatabas/Konkurser och offentliga ackord/'
OUT = Path('data/tillvaxtanalys')
FILES = {
    '05': '05_konkurser_ar_kom.px',
    '13': '13_anstallda_manad_kom_bransch_juridisk_form_popAH.px',
    '14': '14_konkurser_manad_kom_bransch_juridisk_form_storleksklass_popAH.px',
}


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


connection = None
cache_dir = None


def api(table='', query=None):
    global connection
    path = quote(BASE.split('.se', 1)[1] + FILES.get(table, ''), safe='/')
    body = json.dumps(dict(query=query, response={'format': 'json-stat'})).encode() if query else None
    target = None
    if body and cache_dir:
        target = cache_dir / hashlib.sha256(path.encode() + body).hexdigest()
        if target and target.exists():
            try:
                return json.loads(gzip.decompress(target.read_bytes()))
            except (OSError, EOFError, ValueError):
                target.unlink()
    for attempt in range(10):
        try:
            if connection is None or connection.sock is None:
                connection = HTTPSConnection('statistik.tillvaxtanalys.se', timeout=12)
                connection.connect()
                connection.sock.settimeout(120)
            connection.request('POST' if body else 'GET', path, body,
                               {'Content-Type': 'application/json'} if body else {})
            response = connection.getresponse()
            raw = response.read()
            if response.status != 200:
                raise OSError(f'HTTP {response.status}')
            data = json.loads(raw)
            if target:
                temp = target.with_suffix('.tmp')
                temp.write_bytes(gzip.compress(raw, mtime=0))
                temp.replace(target)
            return data
        except (HTTPException, OSError, ValueError) as error:
            if connection:
                connection.close()
            connection = None
            if attempt == 9:
                raise
            print('Nytt försök', table, error, flush=True)
            time.sleep(min(2 ** (attempt + 1), 45))


def versions():
    catalog = {row['id']: row['updated'] for row in api() if row['id'] in FILES.values()}
    require(all(catalog.get(f) for f in FILES.values()), 'Uppdateringstid saknas')
    return catalog


def select(code, values, filt='item'):
    return dict(code=code, selection=dict(filter=filt, values=values))


COUNTIES = [
    '01 Stockholms län',
    '03 Uppsala län',
    '04 Södermanlands län',
    '05 Östergötlands län',
    '06 Jönköpings län',
    '07 Kronobergs län',
    '08 Kalmars län',
    '09 Gotlands län',
    '10 Blekinges län',
    '12 Skåne län',
    '13 Hallands län',
    '14 Västra Götalands län',
    '17 Värmlands län',
    '18 Örebro län',
    '19 Västmanlands län',
    '20 Dalarnas län',
    '21 Gävleborgs län',
    '22 Västernorrlands län',
    '23 Jämtlands län',
    '24 Västerbottens län',
    '25 Norrbottens län',
]


def decode(data, query):
    dim = data['dimension']
    require(dim['id'] == [q['code'] for q in query], dim['id'])
    sizes = []
    for q in query:
        values = q['selection']['values']
        idx = dim[q['code']]['category']['index']
        require(idx == {k: i for i, k in enumerate(values)}, (q['code'], list(idx)[:3]))
        sizes.append(len(values))
    raw = data['value']
    require(dim['size'] == sizes and len(raw) == math.prod(sizes), 'Ofullständig matris')
    status = data.get('status', {})
    if isinstance(status, list):
        status = {str(i): s for i, s in enumerate(status) if s}
    require(isinstance(status, dict), 'Okänd statuskodning')
    for i, x in enumerate(raw):
        require(x is None or (type(x) is int and x >= 0), 'Ogiltigt antal')
        if x is None:
            status.setdefault(str(i), 'null')
    return raw, status


def blocks(table, meta, level, regions, periods):
    annual = len(periods[0]) == 4
    width = math.prod(len(v['values']) for v in meta[2:])
    step = max(1, 90000 // (width * len(regions)))
    for i in range(0, len(periods), step):
        times = periods[i:i+step]
        query = [select('Tid', times, 'agg:År.agg' if annual else 'agg:Månad.agg'),
                 select('Region', regions, 'item' if level == 'Kommun' else f'agg:{level}.agg')]
        query.extend(select(v['code'], v['values']) for v in meta[2:])
        raw, status = decode(api(table, query)['dataset'], query)
        n = len(regions)*width
        for j, period in enumerate(times):
            offset = j*n
            flags = {int(k)-offset: v for k, v in status.items() if offset <= int(k) < offset+n}
            yield period, raw[offset:offset+n], flags
        time.sleep(1.1)


def pack(values, flags):
    return {'size': len(values), 'nonzero': {i: x for i, x in enumerate(values) if x},
            'status': flags, 'missing': [i for i, x in enumerate(values) if x is None]}


def reference(meta, years, municipalities):
    query = [select('Tid', years), select('Kommun', municipalities),
             select('variabel', meta[2]['values'])]
    require(meta[2]['values'] == ['0', '1'] and 'anställda' in meta[2]['valueTexts'][1],
            'Ändrade mått i tabell 05')
    raw, flags = decode(api('05', query)['dataset'], query)
    return {(y, m, t): (raw[i], flags.get(str(i)))
            for i, (y, m, t) in enumerate(
                (y, m, t) for y in years for m in municipalities for t in ('14', '13'))}


def compare(counters, key, a, b):
    if a is None or b is None:
        counters[key + '_missing'] += 1
    elif a == b:
        counters[key + '_equal'] += 1
    else:
        counters[key + '_different'] += 1


def process(table, meta, level, regions, months, years, ref, files):
    width = math.prod(len(v['values']) for v in meta[2:])
    counts = Counter()
    parts = {}
    totals = {}
    for periods in (years, months):
        for p, values, flags in blocks(table, meta, level, regions, periods):
            parts.setdefault(p[:4], {})[p] = pack(values, flags)
            counts['cells'] += len(values)
            counts['flagged'] += len(flags)
            for i, region in enumerate(regions):
                row = values[i*width:(i+1)*width]
                total = None if None in row or any(i*width <= k < (i+1)*width for k in flags) else sum(row)
                totals[p, region] = total
                if len(p) == 4 and level == 'Kommun' and (p, region, table) in ref:
                    control, mark = ref[p, region, table]
                    compare(counts, 'table05', total, None if mark else control)
                    counts['table05_flagged'] += bool(mark)
            if p.endswith('M12'):
                print(table, level, p, flush=True)
    for year in years:
        monthly = [parts[year][f'{year}M{i:02}'] for i in range(1, 13)]
        annual = parts[year][year]
        sums = Counter()
        unknown = set(annual['status'])
        for part in monthly:
            sums.update(part['nonzero'])
            unknown.update(part['status'])
        keys = sums.keys() | annual['nonzero'].keys() | unknown
        counts['months_equal'] += annual['size'] - len(keys)
        for k in keys:
            compare(counts, 'months', None if k in unknown else sums[k], annual['nonzero'].get(k, 0))
    for year, payload in parts.items():
        name = f'{table}-{level.lower().replace("ä", "a")}-{year}.json.gz'
        encoded = gzip.compress(json.dumps(payload, separators=(',', ':')).encode(), mtime=0)
        (OUT / name).write_bytes(encoded)
        files[name] = hashlib.sha256(encoded).hexdigest()
    print(table, level, counts, flush=True)
    return counts, totals


def main():
    global cache_dir
    current = versions()
    if os.getenv('TA_CACHE'):
        version = hashlib.sha256(json.dumps(current, sort_keys=True).encode()).hexdigest()
        cache_dir = Path(os.environ['TA_CACHE']) / version
        cache_dir.mkdir(parents=True, exist_ok=True)
    manifest = OUT / 'manifest.json'
    old = json.loads(manifest.read_text()) if manifest.exists() else {}
    if (old.get('updated') == current and os.getenv('FORCE') != 'true'
            and old.get('files') and all((OUT / name).exists() and
            hashlib.sha256((OUT / name).read_bytes()).hexdigest() == digest
            for name, digest in old['files'].items())):
        print('Oförändrade källor och verifierade filer')
        return
    OUT.mkdir(parents=True, exist_ok=True)
    metadata = {t: api(t)['variables'] for t in FILES}
    months = metadata['14'][0]['values']
    municipalities = metadata['14'][1]['values']
    years = [m[:4] for m in months if m.endswith('M12')]
    expected = [f'{2009+i//12}M{i%12+1:02}' for i in range(len(months))]
    require(months == expected and len(months) >= max(215, len(old.get('months', []))),
            'Lucka eller kortare historik')
    require(len(municipalities) == len(set(municipalities)) == 290, 'Kommunindelning ändrad')
    for t, sizes in [('13', [13, 3, 1]), ('14', [13, 3, 7, 1])]:
        meta = metadata[t]
        require(meta[0]['values'] == months and meta[1]['values'] == municipalities
                and [len(v['values']) for v in meta[2:]] == sizes, 'Dimensioner ändrade')
    levels = {'Riket': ['00 Riket'], 'Län': COUNTIES, 'Kommun': municipalities}
    control_years = [y for y in years if y in metadata['05'][0]['values']]
    require(control_years[:17] == years[:17], 'Kontrollår saknas')
    ref = reference(metadata['05'], control_years, municipalities)
    files, report = {}, {}
    for t in ('13', '14'):
        for level, regions in levels.items():
            counts, totals = process(t, metadata[t], level, regions, months, years, ref, files)
            report[t + '-' + level] = counts
            if level == 'Riket':
                national = {p: v for (p, _), v in totals.items()}
            else:
                for p in months + years:
                    rows = [totals[p, r] for r in regions]
                    compare(counts, 'national', national[p], None if None in rows else sum(rows))
    require(versions() == current, 'Källan uppdaterades under körningen')
    print(json.dumps(report, indent=2))
    require(not any(v for c in report.values() for k, v in c.items() if k.endswith('_different')),
            'Numeriska avvikelser, tidigare version behålls')
    doc = dict(source=BASE, updated=current, metadata=metadata, months=months, years=years,
               regions=levels, control_years=control_years, checks=report, files=files)
    manifest.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n', encoding='utf8')
    print(len(files), 'filer, byte:', sum((OUT / f).stat().st_size for f in files))


if __name__ == '__main__':
    main()
