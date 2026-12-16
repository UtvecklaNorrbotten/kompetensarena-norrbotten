import unittest
from scripts.tillvaxtanalys import compare, decode, pack, select, Counter


class TestImport(unittest.TestCase):
    def setUp(self):
        self.q = [select('Tid', ['2024', '2025', '2026'])]
        self.d = {'dimension': {'id': ['Tid'], 'size': [3], 'Tid': {'category': {
            'index': {'2024': 0, '2025': 1, '2026': 2}}}},
            'value': [0, None, 7], 'status': {'1': '..'}}

    def test_round_trip(self):
        data = pack(*decode(self.d, self.q))
        self.assertEqual(data, {'size': 3, 'missing': [1], 'status': {'1': '..'}, 'nonzero': {2: 7}})

    def test_truncated(self):
        self.d['value'].pop()
        with self.assertRaises(ValueError):
            decode(self.d, self.q)

    def test_reordered(self):
        self.q[0]['selection']['values'].reverse()
        with self.assertRaises(ValueError):
            decode(self.d, self.q)

    def test_comparison(self):
        c = Counter()
        for a in [None, 0, 7]:
            compare(c, 'control', a, 0)
        self.assertEqual(c, dict(control_missing=1, control_equal=1, control_different=1))
