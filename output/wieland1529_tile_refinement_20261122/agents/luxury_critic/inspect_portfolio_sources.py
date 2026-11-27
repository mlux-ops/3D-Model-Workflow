"""Inspect image metadata on explicit public architect portfolios."""
import json
import urllib.request
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin
ROOT = Path(__file__).resolve().parent
class Photos(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == "img":
            self.rows.append({k: data[k] for k in ("src", "data-src", "data-orig-src", "alt") if k in data})
pages = [
    ("corte", "https://aldenmillerinteriors.com/portfolio-items/corte-madera-powder-room/"),
    ("nki", "https://www.nkidesign.com/santa-monica-art-house"),
]
result=[]
for name, url in pages:
    request=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
    try:
        with urllib.request.urlopen(request,timeout=25) as response:
            html=response.read(3*1024*1024).decode("utf-8",errors="replace")
        parser=Photos()
        parser.feed(html)
        rows=parser.rows
        (ROOT/"evidence"/(name+"-image-index.json")).write_text(json.dumps(rows,indent=2),encoding="utf-8")
        result.append({"page":name,"status":"OK","count":len(rows)})
        print(json.dumps({"page":name,"images":rows[:24]},ensure_ascii=True),flush=True)
    except Exception as error:
        result.append({"page":name,"status":"ERROR","error":str(error)})
        print(json.dumps(result[-1]),flush=True)
(ROOT/"evidence"/"PORTFOLIO_FETCH.json").write_text(json.dumps(result,indent=2),encoding="utf-8")

