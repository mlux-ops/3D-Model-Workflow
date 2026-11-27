"""Inspect the public designer project page for its own published photo URLs."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urljoin
from html import unescape
from datetime import datetime, timezone
import hashlib
import json
import re

role=Path(__file__).resolve().parent
url="https://aldenmillerinteriors.com/portfolio-items/corte-madera-powder-room/"
receipt={"dateUtc":datetime.now(timezone.utc).isoformat(),"sourceUrl":url,"status":"PENDING"}
try:
    request=Request(url,headers={"User-Agent":"Mozilla/5.0"})
    with urlopen(request,timeout=40) as response:
        raw=response.read()
        receipt["responseUrl"]=response.url
    page=raw.decode("utf-8",errors="replace")
    target=role/"references/corte_madera_project.html"
    target.write_bytes(raw)
    candidates=set()
    for value in re.findall(r'(?:src|data-src|data-lazy-src|href)=["\']([^"\']+)["\']',page,re.I):
        value=unescape(value)
        if re.search(r'\.(?:jpg|jpeg|png|webp)(?:\?|$)',value,re.I):
            candidates.add(urljoin(url,value))
    receipt.update({"status":"PUBLIC_PAGE_READ","bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest(),"candidateImageUrls":sorted(candidates)})
except Exception as exc:
    receipt.update({"status":"RETRIEVAL_FAILED_NO_RETRY","error":type(exc).__name__+": "+str(exc)})
(role/"CORTE_MADERA_DISCOVERY.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
print(json.dumps(receipt))
