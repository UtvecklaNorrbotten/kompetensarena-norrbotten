import io
import sys
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from company_accounts.inventory import Inventory, aggregate_for_shared_output, document_concepts


def packet(files):
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w') as archive:
        for name, value in files.items():
            archive.writestr(name, value)
    return output.getvalue()


REPORT = '''<html xmlns:ix="http://www.xbrl.org/2013/inlineXBRL"
 xmlns:x="http://www.xbrl.org/2003/instance"
 xmlns:nil="http://www.w3.org/2001/XMLSchema-instance"
 xmlns:g="http://www.taxonomier.se/se/fr/gen-base/2020-12-01">
 <x:context id="now"><x:period><x:instant>2025-12-31</x:instant></x:period></x:context>
 <ix:nonFraction name="g:Tillgangar" contextRef="now">42</ix:nonFraction>
 <ix:nonFraction name="g:Tillgangar" contextRef="now">42</ix:nonFraction>
 <ix:nonNumeric name="g:Kandidat" contextRef="now" nil:nil="true"/>
 <ix:nonNumeric name="g:Kandidat" xmlns:g="urn:synthetic" contextRef="now">Syntetiskt innehåll</ix:nonNumeric>
 <ix:tuple name="g:Rad"/>
 <div name="g:Ignore"/>
 </html>'''


class InventoryTest(unittest.TestCase):
    def test_namespace_rebinding_duplicates_period_and_nil_are_counted(self):
        concepts = document_concepts(REPORT.encode(), '2025-12-31')
        ns = 'http://www.taxonomier.se/se/fr/gen-base/2020-12-01'
        self.assertEqual(concepts[ns, 'Tillgangar']['period_end_non_nil_facts'], 2)
        self.assertEqual(concepts[ns, 'Kandidat']['period_end_non_nil_facts'], 0)
        self.assertEqual(concepts['urn:synthetic', 'Kandidat']['period_end_non_nil_facts'], 1)
        self.assertEqual(concepts[ns, 'Rad']['tuple'], 1)
        self.assertNotIn((ns, 'Ignore'), concepts)

    def test_package_coverage_deduplicates_between_documents_and_counts_broken_inputs(self):
        package = packet({'a.xhtml': REPORT, 'b.xhtml': REPORT, 'malformed.html': '<broken'})
        test_data = packet({'0000000000_2025-12-31.zip': package, '1111111111_2025-12-31.zip': b'bad'})
        inventory = Inventory()
        with zipfile.ZipFile(io.BytesIO(test_data)) as outer:
            inventory.add_archive(outer)
        result = inventory.result()
        self.assertEqual(result['totals']['report_packages'], 2)
        self.assertEqual(result['totals']['unreadable_packages'], 1)
        self.assertEqual(result['totals']['unreadable_documents'], 1)
        asset = next(row for row in result['concepts'] if row['concept'] == 'Tillgangar')
        self.assertEqual((asset['facts'], asset['documents'], asset['packages']), (4, 2, 1))
        self.assertNotIn('Syntetiskt innehåll', str(result))


    def test_protected_custom_qnames_are_fingerprinted_for_shared_output(self):
        official = 'http://www.taxonomier.se/se/fr/gen-base/2020-12-01'
        result = aggregate_for_shared_output({'concepts': [
            {'namespace': 'urn:synthetic', 'concept': 'SyntheticName', 'packages': 2},
            {'namespace': official, 'concept': 'Tillgangar', 'packages': 3},
        ]})
        first, second = result['concepts']
        self.assertIsNone(first['namespace'])
        self.assertEqual(len(first['concept']), 64)
        self.assertEqual(first['packages'], 2)
        self.assertEqual(second['concept'], 'Tillgangar')
    def test_utf16_dtd_is_rejected(self):
        data = '<!DOCTYPE x [<!ENTITY synthetic "value">]><x>&synthetic;</x>'.encode('utf-16')
        with self.assertRaisesRegex(ValueError, 'DTD'):
            document_concepts(data, '2025-12-31')
