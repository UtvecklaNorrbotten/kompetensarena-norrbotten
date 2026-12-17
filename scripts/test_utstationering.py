import unittest
from unittest.mock import patch
from utstationering import BeautifulSoup, collect, details, update


class TestAV(unittest.TestCase):
    def test_details(self):
        doc = BeautifulSoup("""<main><dl><dt>Kommun</dt><dd>Boden</dd>
        <dt>Land</dt><dd>Finland</dd></dl><ul>
        <li>12 st inom 43 - A</li><li>8 st inom 41 - B</li></ul></main>""", "html.parser")
        self.assertEqual(details(doc, "Boden", 20)["bransch"], {"43": 12, "41": 8})
        self.assertIsNone(details(doc, "Boden", 21)["bransch"])
        with self.assertRaises(ValueError):
            details(doc, "Luleå", 20)

    def test_month(self):
        m = {}
        for day in ("01", "01", "03"):
            update(m, "2026-12-" + day, ["2580", "2582"], [] if day == "03" else [
                dict(n=20, employer="a", place="b", geo="2582", bransch={"43": 12, "41": 8})])
        self.assertEqual(m["25"]["medel"], 10)
        self.assertEqual(m["00"]["land"], {"Okänt": 20})
        self.assertEqual(m["2580"]["max"], 0)
        self.assertEqual(m["2582"]["dagar"], 2)

    @patch("utstationering.form_data", return_value={"C": "0"})
    @patch("utstationering.page")
    def test_duplicate(self, page, _):
        row = """<tr><td>A</td><td>B</td><td>20</td>
          <td><a href="?id=00000000-0000-0000-0000-000000000001">Mer</a></td></tr>"""
        page.return_value = BeautifulSoup("<main><table><thead><th>Arbetsgivare</th>"
            "<th>Plats</th><th>Arbetstagare</th></thead><tbody>" + row * 2 +
            "</tbody></table></main>", "html.parser")
        with self.assertRaisesRegex(ValueError, "dubblett"):
            collect(None, "2580")
