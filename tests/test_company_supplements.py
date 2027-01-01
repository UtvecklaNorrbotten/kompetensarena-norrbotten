"""Synthetic examples: fallback is opt-in, narrow and never silently verified."""
import io
import hashlib
import json
from contextlib import redirect_stdout
from urllib.error import HTTPError
import sys
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from test_company_accounts import report,ORG
from company_accounts.ixbrl import parse
from company_accounts.supplement_accounts import extract_reserved,process,as_zip,run_mode,main

URI='http://xbrl.taxonomier.se/se/fr/gaap/k2/risbs/2017-09-30/se-k2-risbs-2017-09-30.xsd'

def legacy(uri=URI,extra=''):
    dat=report(extra+'<link:schemaRef xmlns:link="http://www.xbrl.org/2003/linkbase" xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="'+uri+'"/>')
    return dat.replace(b'<ix:nonNumeric name="g:FinansiellRapportList" contextRef="p">ArsredovisningMember</ix:nonNumeric>',b'')

def package(*docs):
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w') as z:
        for i,d in enumerate(docs):z.writestr(str(i)+'.xhtml',d)
    return b.getvalue()

class Supplements(unittest.TestCase):
    def test_strict_parser_unchanged_and_reserved_scope_explicit(self):
        with self.assertRaisesRegex(ValueError,'missing report scope'):
            parse(legacy(),ORG,'2025-04-30')
        r=parse(legacy(),ORG,'2025-04-30',allow_legacy_k2=True)
        self.assertEqual(r['metrics']['net_sales'],'1234500')
        self.assertIn('legacy_k2_missing_scope_declaration',r['issues'])
        self.assertEqual(r['provenance']['_report']['scope_basis'],'inferred_legacy_k2_with_reservation')

    def test_other_hosts_versions_frameworks_and_dimensions_refused(self):
        for uri in [URI.replace('xbrl.taxonomier.se','synthetic.example'),URI.replace('2017-09-30','2021-10-31'),URI.replace('/k2/','/k3/')]:
            with self.assertRaises(ValueError):parse(legacy(uri),ORG,'2025-04-30',allow_legacy_k2=True)
        with self.assertRaises(ValueError):
            parse(legacy(extra='<x:explicitMember>synthetic</x:explicitMember>'),ORG,'2025-04-30',allow_legacy_k2=True)
        with self.assertRaises(ValueError):parse(legacy(), '1111111111','2025-04-30',allow_legacy_k2=True)

    def test_company_receivables_from_group_do_not_imply_group_accounts(self):
        extra='<ix:nonFraction name="g:FordringarHosKoncernforetag" contextRef="b" unitRef="sek">100</ix:nonFraction>'
        r=parse(legacy(extra=extra),ORG,'2025-04-30',allow_legacy_k2=True)
        self.assertIn('legacy_k2_missing_scope_declaration',r['issues'])

    def test_security_and_conflicting_reports_still_blocked(self):
        with self.assertRaises(ValueError):parse(b'<!DOCTYPE html>'+legacy(),ORG,'2025-04-30',allow_legacy_k2=True)
        with self.assertRaises(ValueError):extract_reserved(package(legacy(),legacy().replace(b'1 234,5',b'9')),ORG,'2025-04-30')

    def test_nil_metrics_not_invented_and_source_pdf_preserved(self):
        r,sha=extract_reserved(package(legacy(),b'<html/>'),ORG,'2025-04-30')
        self.assertIsNone(r['metrics']['average_employees'])
        with zipfile.ZipFile(io.BytesIO(as_zip(b'%PDF-synthetic'))) as z:
            self.assertEqual(z.read('source.pdf'),b'%PDF-synthetic')

    def test_api_no_documents_checkpoint_has_no_fabricated_source(self):
        class Client:
            def documents(self,org):return []
        r=process({'org_nr':ORG},'api',Client())
        self.assertEqual(r['reason'],'api_no_documents')
        self.assertIsNone(r['package_sha256'])
        self.assertIsNone(r['document'])

class SupplementRecovery(unittest.TestCase):
    def setUp(self):
        self.data=package(legacy())
        self.row={
            'je_id':'synthetic', 'org_nr':ORG, 'period_end':'2025-04-30',
            'archive_etag':'synthetic-etag', 'archive_key':'synthetic/archive.zip',
            'archive_size':1000, 'member_name':'synthetic-package.zip',
            'package_sha256':hashlib.sha256(self.data).hexdigest(),
        }

    def test_bulk_queue_original_fallback_retains_checksum_and_reservation(self):
        outer=io.BytesIO()
        with zipfile.ZipFile(outer,'w') as archive:
            archive.writestr(self.row['member_name'],self.data)
        for status in (403,404):
            with self.subTest(status=status), zipfile.ZipFile(outer) as archive, \
                 patch('company_accounts.import_accounts.api.call',return_value={'signedUrl':'https://synthetic.example'}), \
                 patch('company_accounts.import_accounts.request',side_effect=HTTPError('https://synthetic.example',status,'synthetic',{},None)), \
                 patch('company_accounts.import_accounts.POOL.acquire') as acquire, \
                 patch('company_accounts.supplement_accounts.api.upload') as upload:
                acquire.return_value.__enter__.return_value=archive
                result=process(self.row,'bulk')
                acquire.assert_called_once_with({'key':self.row['archive_key'],'size':self.row['archive_size'],'etag':self.row['archive_etag']})
                upload.assert_called_once_with(self.data,self.row['package_sha256'])
                self.assertEqual(result['package_sha256'],self.row['package_sha256'])
                self.assertEqual(result['quality_status'],'with_reservation')
                self.assertEqual(result['reason'],'legacy_k2_missing_scope')
                self.assertEqual(result['source']['archive_etag'],self.row['archive_etag'])

    def test_signed_private_package_does_not_read_original(self):
        with patch('company_accounts.import_accounts.api.call',return_value={'signedUrl':'https://synthetic.example'}), \
             patch('company_accounts.import_accounts.request',return_value=io.BytesIO(self.data)), \
             patch('company_accounts.import_accounts.POOL.acquire') as acquire, \
             patch('company_accounts.supplement_accounts.api.upload') as upload:
            result=process(self.row,'bulk')
            acquire.assert_not_called()
            upload.assert_called_once_with(self.data,self.row['package_sha256'])
            self.assertEqual(result['package_sha256'],self.row['package_sha256'])

    def test_wrong_original_hash_not_uploaded_or_acknowledged(self):
        bad={**self.row,'package_sha256':'0'*64}
        outer=io.BytesIO()
        with zipfile.ZipFile(outer,'w') as archive:
            archive.writestr(bad['member_name'],self.data)
        with zipfile.ZipFile(outer) as archive, \
             patch('company_accounts.import_accounts.api.call',return_value={'signedUrl':'https://synthetic.example'}), \
             patch('company_accounts.import_accounts.request',side_effect=HTTPError('https://synthetic.example',403,'synthetic',{},None)), \
             patch('company_accounts.import_accounts.POOL.acquire') as acquire, \
             patch('company_accounts.supplement_accounts.api.upload') as upload:
            acquire.return_value.__enter__.return_value=archive
            with self.assertRaisesRegex(ValueError,'Original package differs'):
                process(bad,'bulk')
            upload.assert_not_called()

    def test_old_queue_shape_failure_does_not_block_api_or_greenwash(self):
        bulk={k:v for k,v in self.row.items() if k not in ('archive_key','archive_size','member_name')}
        api_row={'je_id':'synthetic-api','org_nr':ORG,'period_end':None}
        class Client:
            requests=1
            def documents(self,org): return []
        def fake_queue(mode,after=None):
            if mode=='bulk': return [bulk]
            return [] if after else [api_row]
        stream=io.StringIO()
        with patch('sys.argv',['supplement_accounts','--api-limit','1']), \
             patch('company_accounts.supplement_accounts.Client',Client), \
             patch('company_accounts.supplement_accounts.queue',side_effect=fake_queue), \
             patch('company_accounts.supplement_accounts.api.call',return_value={'signedUrl':'https://synthetic.example'}) as call, \
             patch('company_accounts.import_accounts.request',side_effect=HTTPError('https://synthetic.example',403,'synthetic',{},None)), \
             redirect_stdout(stream):
            with self.assertRaises(SystemExit) as exc: main()
        self.assertEqual(exc.exception.code,1)
        writes=[c for c in call.call_args_list if c.args[0]=='supplement-result']
        self.assertEqual(len(writes),1)
        self.assertEqual(writes[0].args[1]['je_id'],'synthetic-api')
        self.assertEqual(writes[0].args[1]['result']['reason'],'api_no_documents')
        records=[json.loads(line) for line in stream.getvalue().splitlines()]
        self.assertEqual(records[0]['mode'],'bulk')
        self.assertEqual(records[0]['stage'],'read_and_parse')
        self.assertEqual(records[0]['missing_field'],'archive_key')
        self.assertEqual(records[1]['mode'],'api')
        self.assertEqual(records[1]['completed'],1)
        self.assertNotIn('synthetic',stream.getvalue())

    def test_unknown_keyerror_content_is_not_logged(self):
        stream=io.StringIO()
        with patch('company_accounts.supplement_accounts.queue',return_value=[self.row]), \
             patch('company_accounts.supplement_accounts.process',side_effect=KeyError('synthetic-secret')), \
             patch('company_accounts.supplement_accounts.api.call') as call,redirect_stdout(stream):
            self.assertFalse(run_mode('bulk',1))
        call.assert_not_called()
        self.assertNotIn('synthetic-secret',stream.getvalue())
        self.assertNotIn('missing_field',json.loads(stream.getvalue()))

    def test_both_modes_complete_without_hidden_failure(self):
        with patch('sys.argv',['supplement_accounts']),patch('company_accounts.supplement_accounts.run_mode',return_value=True) as run:
            main()
        self.assertEqual([c.args for c in run.call_args_list],[('bulk',1000),('api',500)])


if __name__=='__main__':unittest.main()
