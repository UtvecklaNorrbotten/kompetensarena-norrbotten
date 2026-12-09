import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from company_accounts.contact_signals import find_signals, signal_keys


class ContactSignals(unittest.TestCase):
    def test_exact_corporate_matching_and_provenance_without_values(self):
        a, b = '9920000008', '9920000016'
        rows = [
            {'org_number': a, 'kind': 'website', 'value': 'https://www.synthetic.example/path',
             'verified_organization_contact': True, 'source_reference': 'https://sources.example/a',
             'observed_on': '2026-12-01'},
            {'org_number': b, 'kind': 'role_email', 'value': 'INFO@synthetic.example',
             'verified_organization_contact': True, 'source_reference': 'https://sources.example/b',
             'observed_on': '2026-12-02'},
        ]
        result = find_signals(rows)
        [signal] = result['signals']
        self.assertEqual(signal['kind'], 'shared_domain')
        self.assertEqual(signal['companies'], [a, b])
        self.assertEqual(len(signal['sources']), 2)
        self.assertNotIn('INFO@', str(result))
        self.assertNotIn('synthetic.example', str(result))

    def test_conservative_normalization(self):
        self.assertEqual(list(signal_keys('switchboard', '+46 (0) 920-123 45')),
                         list(signal_keys('switchboard', '0920-12345')))
        self.assertFalse(list(signal_keys('role_email', 'person@synthetic.example')))
        self.assertFalse(list(signal_keys('role_email', 'info@gmail.com')))
        self.assertFalse(list(signal_keys('website', 'https://[::1]/')))
        self.assertFalse(list(signal_keys('business_address', {
            'street': 'c/o Syntetisk Gata 1', 'postcode': '123 45', 'country': 'SE'
        })))
        self.assertNotEqual(list(signal_keys('business_address', {
            'street': 'Syntetisk Gata 1', 'postcode': '123 45', 'country': 'SE'
        })), list(signal_keys('business_address', {
            'street': 'Syntetisk Gata 1', 'postcode': '111 11', 'country': 'SE'
        })))

    def test_no_signal_for_values_without_valid_provenance(self):
        result = find_signals([{
            'org_number': '9920000008', 'kind': 'website', 'value': 'synthetic.example',
            'verified_organization_contact': True, 'source_reference': 'https://sources.example/a?secret=a',
            'observed_on': '2026-12-01',
        }])
        self.assertEqual(result['input']['missing_valid_provenance'], 1)
        self.assertEqual(result['signals'], [])
