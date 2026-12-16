"""Stream the pinned public RR/REPEX CSV files; retain only requested LEIs."""
import csv
import hashlib
import io
import os
import tempfile
import urllib.parse
import zipfile
from collections import defaultdict
from .client import LEI,MANIFEST,GleifError

# DeletedAt exists in delta files but is absent from verified full Golden Copies.
# If present, it remains in each selected row and is checked by relation().
FIELDS={'rr':{'Relationship.StartNode.NodeID','Relationship.EndNode.NodeID','Relationship.RelationshipType',
              'Relationship.RelationshipStatus','Registration.RegistrationStatus',
              'Relationship.StartNode.NodeIDType','Relationship.EndNode.NodeIDType'},
        'repex':{'LEI','Exception.Category','Exception.Reason.1'}}
VERSIONS={'rr':'RR_2.1','repex':'REPEX_2.1'}
DIRECT = 'IS_DIRECTLY_CONSOLIDATED_BY'
CHILD_LIMIT = 100


def read_csv(path,kind,needed,expected_count,children=None):
    selected=defaultdict(list);n=0
    with zipfile.ZipFile(path) as z:
        entries=[i for i in z.infolist() if not i.is_dir()]
        if len(entries)!=1 or not entries[0].filename.endswith('.csv') or entries[0].file_size>4_000_000_000:
            raise GleifError('Unexpected GLEIF archive')
        with io.TextIOWrapper(z.open(entries[0]),encoding='utf-8-sig',newline='') as f:
            reader=csv.DictReader(f)
            if not FIELDS[kind].issubset(reader.fieldnames or []):raise GleifError('Unknown GLEIF CSV contract')
            idkey='Relationship.StartNode.NodeID' if kind=='rr' else 'LEI'
            for row in reader:
                n+=1
                if None in row:raise GleifError('Invalid CSV width')
                if children is not None and row['Relationship.EndNode.NodeID'] in needed:
                    parent = row['Relationship.EndNode.NodeID']
                    child = row[idkey]
                    if (row['Relationship.RelationshipType'] == DIRECT
                        and row['Relationship.RelationshipStatus'] == 'ACTIVE'
                        and row['Registration.RegistrationStatus'] in ('PUBLISHED', 'LAPSED')
                        and row['Relationship.EndNode.NodeIDType'] == 'LEI'
                        and row['Relationship.StartNode.NodeIDType'] == 'LEI'
                        and LEI.fullmatch(child) and child != parent and not row.get('DeletedAt')):
                        entry = children[parent]
                        if len(entry) <= CHILD_LIMIT:
                            entry.add(child)
                if row[idkey] in needed:
                    selected[row[idkey]].append({k:v for k,v in row.items() if v})
    if n!=expected_count:raise GleifError('GLEIF source record count mismatch')
    return dict(selected)



def bulk_response(client,url):
    # GLEIF documents leidata-preview as the legacy Golden Copy domain.
    # Keep the manifest-pinned path; never switch version or follow arbitrary redirects.
    try:
        return client.response(url),url
    except GleifError as exc:
        if str(exc)!='GLEIF HTTP 403 resource=bulk':raise
        u=urllib.parse.urlparse(url)
        if u.scheme!='https' or u.netloc!='goldencopy.gleif.org' or not u.path.startswith('/storage/golden-copy-files/') or u.query or u.fragment:
            raise GleifError('Untrusted bulk mirror path') from None
        mirror='https://leidata-preview.gleif.org'+u.path
        print('{"phase":"bulk_mirror_fallback"}',flush=True)
        return client.response(mirror),mirror


def load(client,needed):
    data=client.json(MANIFEST)['data'];release=data['publish_date'];manifest={};selected={}
    children = defaultdict(set)
    child_ids = set()
    for kind in ('rr','repex'):
        f=data[kind]['full_file']['csv'];u=urllib.parse.urlparse(f['url'])
        if f['cdf_version']!=VERSIONS[kind] or data[kind]['publish_date']!=release or f['format']!='csv':
            raise GleifError('Unknown GLEIF release contract')
        if u.scheme!='https' or u.netloc!='goldencopy.gleif.org' or not u.path.startswith('/storage/golden-copy-files/') or u.query or u.fragment:
            raise GleifError('Untrusted bulk source')
        if not 0<f['size']<=120_000_000:raise GleifError('GLEIF file size outside bound')
        # The source files are temporary, never uploaded as Actions artifacts.
        with tempfile.TemporaryDirectory(prefix='gleif-') as directory:
            path=os.path.join(directory,kind+'.zip');sha=hashlib.sha256();size=0
            response,download_url=bulk_response(client,f['url'])
            with response,open(path,'wb') as out:
                while True:
                    chunk=response.read(1024*1024)
                    if not chunk:break
                    size+=len(chunk)
                    if size>f['size']:raise GleifError('Oversized GLEIF bulk source')
                    sha.update(chunk);out.write(chunk)
            if size!=f['size']:raise GleifError('Incomplete GLEIF download')
            if kind == 'rr':
                selected[kind] = read_csv(path, kind, needed, f['record_count'], children)
                # Re-read the pinned file for all candidate children's records.
                # This keeps competing parents visible and avoids global graph storage.
                child_ids = {child for ids in children.values() if len(ids) <= CHILD_LIMIT for child in ids}
                if child_ids - needed:
                    selected[kind].update(read_csv(path, kind, child_ids - needed, f['record_count']))
            else:
                selected[kind] = read_csv(path, kind, needed | child_ids, f['record_count'])
            manifest[kind]={'url':f['url'],'download_url':download_url,'sha256':sha.hexdigest(),'size':size,
                'record_count':f['record_count'],'cdf_version':f['cdf_version']}
    selected['children'] = dict(children)
    return selected,{'release':release,'files':manifest,'license':'CC0-1.0'}
