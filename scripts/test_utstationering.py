import unittest
from unittest.mock import patch
from utstationering import BeautifulSoup, collect, details, update


class TestAV(unittest.TestCase):
    def test_av_tls_chain_keeps_normal_verification(self):
        import hashlib
        import ssl
        from utstationering import AVAdapter, AV_INTERMEDIATE, URL, session
        der = ssl.PEM_cert_to_DER_cert(AV_INTERMEDIATE.read_text())
        self.assertEqual(hashlib.sha256(der).hexdigest(),
                         "c6270a150691fbe190d831f5139bdfeecf7b298b4fa0ca17306a69d7e91e7ba2")
        adapter = session.get_adapter(URL)
        self.assertIsInstance(adapter, AVAdapter)
        self.assertNotIsInstance(session.get_adapter("https://example.org/"), AVAdapter)
        self.assertTrue(session.verify)
        self.assertEqual(adapter.context.verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(adapter.context.check_hostname)
        if hasattr(ssl, "VERIFY_X509_PARTIAL_CHAIN"):
            self.assertFalse(adapter.context.verify_flags & ssl.VERIFY_X509_PARTIAL_CHAIN)
        self.assertIs(adapter.poolmanager.connection_pool_kw["ssl_context"], adapter.context)

    @patch("utstationering.time.sleep")
    @patch("utstationering.session.request")
    def test_tls_failure_logs_only_method_and_verify_code(self, request, _):
        import ssl
        import requests
        from io import StringIO
        from contextlib import redirect_stdout
        from utstationering import page
        cause = ssl.SSLCertVerificationError("sensitive-example-detail")
        cause.verify_code = 20
        error = requests.exceptions.SSLError(cause)
        request.side_effect = error
        out = StringIO()
        with redirect_stdout(out), self.assertRaises(requests.exceptions.SSLError) as raised:
            page()
        self.assertIs(raised.exception, error)
        self.assertEqual(out.getvalue().strip(), "AV certifikatverifiering GET kod 20")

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

        recovery = {}
        with self.assertRaisesRegex(ValueError, "dubblett"):
            collect(None, "2580", recovery=recovery)
        page.return_value = BeautifulSoup(str(page.return_value).replace("000000000001", "000000000002"), "html.parser")
        self.assertEqual(len(collect(None, "2580", recovery=recovery)), 2)

    def test_overlap(self):
        doc = BeautifulSoup("""<main><dl><dt>Kommun</dt><dd>Boden</dd></dl>
            <li>20 st inom 00 - Bransch saknas</li><li>20 st inom 43 - B</li></main>""",
            "html.parser")
        self.assertEqual(details(doc, "Boden", 20)["bransch"], {"43": 20})

    def test_register(self):
        from jamfor_utstationering import compare
        row = dict(start="2026-12-17", slut="2026-12-17", arbetstagar_id="X",
                   kommun="2582", yrkeskod="0010")
        sample = [row, row, dict(row, arbetstagar_id=""), dict(row, kommun="0180"),
                  dict(row, slut="2026-12-16")]
        result = compare(sample, {"date": "2026-12-17", "rows": {}}, "25")
        self.assertEqual(result["unika_arbetstagar_id"], 1)
        self.assertEqual(result["register_rader"], 3)
        self.assertEqual(result["utan_arbetstagar_id"], 1)
        self.assertEqual(result["ogiltiga_perioder"], 1)
        self.assertEqual(result["unika_id_per_grupp"]["yrkeskod"], {"0010": 1})


    def test_recheck(self):
        m = {}
        row = dict(n=20, employer="a", place="b", geo="2582")
        for r in (row, dict(row, bransch={"43": 20}), row):
            update(m, "2026-12-17", ["2582"], [r])
        self.assertEqual(m["00"]["bransch"], {"43": 20})
        self.assertEqual(m["25"]["dagar"], 1)
        self.assertEqual(m["2582"]["persondagar"], 20)

    def test_private_fields(self):
        import json
        doc = BeautifulSoup("""<main><dl><dt>Kommun</dt><dd>Boden</dd>
            <dt>Registernummer</dt><dd>000ABC</dd><dt>Land</dt><dd>Finland</dd></dl>
            <li>20 st inom 43 - Specialiserad verksamhet</li></main>""", "html.parser")
        data = details(doc, "Boden", 20)
        self.assertEqual(data["registration"], "000ABC")
        self.assertEqual(data["labels"], {"43": "Specialiserad verksamhet"})
        m = {}
        update(m, "2026-12-17", ["2582"], [
            dict(n=20, employer="Exempelbolag", place="Testgata", geo="2582", **data)])
        for value in ("Exempelbolag", "Testgata", "000ABC", "Specialiserad"):
            self.assertNotIn(value, json.dumps(m))

    def test_details_per_posting(self):
        from datetime import date
        from utstationering import detail_queue, DETAIL_LIMIT
        base = dict(geo="2582", employer="Exempel", place="Plats", n=4)
        old = {"a": dict(base, checked="2026-12-17", land="Finland",
                         registration="001", labels={}, yrke=None, bransch={"43": 4})}
        rows = {"a": base.copy(), "b": base.copy()}
        self.assertEqual(detail_queue(rows, old, date(2026, 12, 18)), ["b"])
        self.assertNotIn("bransch", rows["b"])
        self.assertEqual(rows["a"]["bransch"], {"43": 4})
        self.assertEqual(detail_queue({"a": dict(base, n=5)}, old, date(2026, 12, 18)), ["a"])
        self.assertEqual(detail_queue({"a": base.copy()}, old, date(2026, 12, 24)), [])
        self.assertEqual(DETAIL_LIMIT, 3000)

    @patch("utstationering.page")
    def test_page_size_and_next_link(self, page):
        form = BeautifulSoup('<form id="posting-search-form"><select id="E">'
                             '<option value="43">Bygg</option></select></form>', "html.parser")
        def result(i, link=""):
            return BeautifulSoup(f"""<main><table><thead><th>Arbetsgivare</th>
                <th>Plats</th><th>Arbetstagare</th></thead><tbody>
                <tr><td>A</td><td>B</td><td>{i}</td><td>
                <a href="?id=00000000-0000-0000-0000-00000000000{i}">Mer</a>
                </td></tr></tbody></table>{link}</main>""", "html.parser")
        page.side_effect = [result(1, '<a rel="next" href="?page=2&amp;SelectedCounties=2582">Nästa</a>'),
                            result(2)]
        rows = collect(form, "2582")
        self.assertEqual(page.call_args_list[0].kwargs["data"]["SelectedHitsPerPage"], "1000")
        self.assertEqual(page.call_count, 2)
        self.assertEqual(len(rows), 2)
        self.assertEqual(sum(r["n"] for r in rows.values()), 3)

    def test_expiry_and_return(self):
        from datetime import date
        from utstationering import detail_queue
        row = dict(geo="2582", employer="A", place="B", n=4)
        old = {"x": dict(row, checked="2026-12-01", land="Finland",
                         registration="001", labels={}, yrke=None, bransch={"43": 4})}
        for days, age in [(30, 30), (7, 7)]:
            rows = {"x": row.copy()}
            self.assertEqual(detail_queue(rows, old, date(2026, 12, 1 + days), age), ["x"])
            self.assertNotIn("bransch", rows["x"])
        self.assertEqual(detail_queue({"x": row}, {}, date(2026, 12, 2)), ["x"])

    def test_sample(self):
        from datetime import date
        from utstationering import detail_queue, quality
        rows = {str(i): dict(geo="2582", employer="A", place="B", n=4) for i in range(100)}
        old = {k: dict(v, checked="2026-12-01", land="Finland", registration="001",
                       labels={}, yrke=None, bransch={"43": 4}) for k, v in rows.items()}
        audit = {}
        queue = detail_queue(rows, old, date(2026, 12, 2), audit=audit)
        self.assertEqual(len(set(queue)), 5)
        rows[queue[0]].update(checked="2026-12-02", bransch={"41": 4})
        quality(rows, old, queue, audit, "2026-12-02")
        self.assertEqual((audit["sampled"], audit["branch_changes"], audit["pending"]), (1, 1, 4))
