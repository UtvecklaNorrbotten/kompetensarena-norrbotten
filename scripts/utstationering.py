from collections import Counter, defaultdict
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.parse import urljoin, urlsplit, parse_qs
from pathlib import Path
import json
import re
import time

import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

URL = "https://www.av.se/arbetsmiljoarbete-och-inspektioner/e-tjanster-och-blanketter/sok-utstationering/"
session = requests.Session()
session.mount("https://", HTTPAdapter(max_retries=Retry(
    total=2, backoff_factor=2, status_forcelist=[502, 503, 504], allowed_methods=["GET", "POST"])))


def page(url=URL, data=None, params=None):
    if not url.startswith(URL):
        raise ValueError("Oväntad länk")
    time.sleep(0.6)
    res = session.request("POST" if data else "GET", url, data=data, params=params, timeout=40)
    res.raise_for_status()
    return BeautifulSoup(res.content, "html.parser", from_encoding="utf-8")


def form_data(doc, code):
    form = doc.select_one("#posting-search-form")
    fields = {e["name"]: e.get("value", "") for e in form.select('input[type=hidden][name]')}
    codes = [o["value"] for o in form.select("#E option[value]") if o["value"] not in ("", "0")]
    if not codes:
        raise ValueError("Branscher saknas")
    fields.update(SelectedCounties=code, Expertises=" ".join(codes),
                  C="0", E="0", ContractorName="", SelectedHitsPerPage="50")
    return fields


def probe():
    doc = page()
    print("Kommuner", len(doc.select("#C option")), flush=True)
    for code in ("2582", "2580"):
        data = form_data(doc, code)
        for method in ("POST", "GET"):
            try:
                result = page(data=data) if method == "POST" else page(
                    params={k: v for k, v in data.items() if not k.startswith("_")})
                main = result.select_one("main")
                print(code, method, len(main.select("tbody tr")),
                      [x.get_text(strip=True) for x in main.select("thead th")][:6],
                      [s.strip()[:65] for s in main.stripped_strings if re.search(
                          r"träff|resultat|visar|sökning gav", s, re.I)][-6:],
                      bool(result.select_one('a[rel=next]')), flush=True)
            except Exception as exc:
                print(method, type(exc).__name__)


if __name__ == "__main__":
    probe()
