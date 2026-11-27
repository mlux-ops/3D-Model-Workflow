"""Read official public product pages and list observed asset URLs; no forms, messages or scene edits."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html import unescape
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "source_candidates/r01"
PAGES = [
    ("milestone_sand_2448", "https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-sand", "URBANLIVING|urban-living|sand"),
    ("milestone_sand_2424", "https://www.milestonetiles.com/products/urban-living-24x24-matte-porcelain-tile-in-sand", "URBANLIVING|urban-living|sand"),
    ("milestone_dustblue_2448", "https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-dust-blue", "URBANLIVING|urban-living|dust"),
    ("elm_cortar_clay", "https://www.elmsurfaces.com/product/cortar-clay", "clay|cortar"),
    ("elm_cortar_bone", "https://www.elmsurfaces.com/product/cortar-bone", "bone|cortar"),
    ("elm_bone_reed", "https://www.elmsurfaces.com/product/bone-reed-cortar", "bone|reed|cortar"),
    ("elm_cozy_sage", "https://www.elmsurfaces.com/product/cozy-sage", "sage|cozy|homey"),
    ("elm_espresso", "https://www.elmsurfaces.com/product/espresso", "espresso|plaster"),
    ("msi_cordova", "https://www.msisurfaces.com/porcelain-cordova/avorio/", "cordova|avorio"),
    ("msi_soreno_ivory", "https://www.msisurfaces.com/porcelain-soreno/ivory/", "soreno|ivory"),
    ("msi_soreno_taupe", "https://www.msisurfaces.com/porcelain-soreno/taupe/", "soreno|taupe"),
    ("porcelanosa_caliza", "https://store.porcelanosa.com/us/bottega-caliza-23x47", "bottega|caliza|100280172"),
]


class Assets(HTMLParser):
    def __init__(self, base):
        super().__init__()
        self.base = base
        self.rows = []
        self.jsonld = []
        self.in_jsonld = False

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        self.in_jsonld = tag == "script" and data.get("type") == "application/ld+json"
        for key in ("href", "src", "data-src", "data-original", "data-zoom-image", "data-image", "poster", "content"):
            value = data.get(key)
            if not value or (key == "content" and not re.search(r"image|url", data.get("property", "")+data.get("name", ""), re.I)):
                continue
            self.add(tag, key, value, data.get("alt") or data.get("title") or "")
        for key in ("srcset", "data-srcset"):
            for candidate in (data.get(key) or "").split(","):
                value = candidate.strip().split(" ")[0]
                if value:
                    self.add(tag, key, value, data.get("alt") or "")

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_jsonld = False

    def handle_data(self, value):
        if self.in_jsonld:
            try:
                self.jsonld.append(json.loads(value))
            except ValueError:
                self.jsonld.append({"unparsedJsonLdLength": len(value)})

    def add(self, tag, attr, value, label):
        value = unescape(value)
        url = urljoin(self.base, value)
        parts = urlsplit(url)
        if parts.scheme not in ("http", "https"):
            return
        if re.search(r"\.(?:png|jpe?g|webp|tiff?|exr|zip|rar|sbsar|blend|obj|mtl|pdf)(?:$|[?#])", url, re.I):
            self.rows.append({"url": url, "tag": tag, "attribute": attr, "label": label})


def fetch(row):
    key, url, token = row
    result = {"id": key, "pageUrl": url, "dateUtc": datetime.now(timezone.utc).isoformat()}
    try:
        request = Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "text/html"})
        with urlopen(request, timeout=25) as response:
            body = response.read(8*1024*1024+1)
            assert len(body) <= 8*1024*1024, "Page exceeds bounded 8 MB capture"
            result.update({"httpStatus": response.status, "resolvedUrl": response.url, "contentType": response.headers.get("Content-Type")})
        path = OUTPUT / "pages" / f"{key}.html"
        assert not path.exists(), "Preserve prior capture"
        path.write_bytes(body)
        text = body.decode("utf-8", errors="replace")
        parser = Assets(url)
        parser.feed(text)
        # Embedded strings are read as data only; nothing in a page is executed.
        normalized = unescape(text.replace("\\/", "/").replace("\\u0026", "&"))
        for value in re.findall(r'(?:https?:)?//[^\s<>"\x27\\]+', normalized):
            parser.add("embedded-string", "url", value, "")
        unique = {}
        for asset in parser.rows:
            unique.setdefault(asset["url"], asset)
        assets = list(unique.values())
        candidates = [asset for asset in assets if re.search(token, asset["url"]+" "+asset["label"], re.I)]
        result.update({"status": "PUBLIC_PAGE_CAPTURED", "localPath": str(path), "bytes": len(body),
                       "sha256": hashlib.sha256(body).hexdigest(), "observedAssets": assets,
                       "productNamedCandidates": candidates, "structuredProductData": parser.jsonld,
                       "qualification": "Observed URLs only. Labels and filenames do not establish distinct tile faces, exact supplied product or texture suitability. No candidate image downloaded or native appearance changed."})
    except Exception as error:
        result.update({"status": "CAPTURE_FAILED", "errorType": type(error).__name__, "error": str(error),
                       "cause": "Unknown unless explicitly stated in the returned HTTP/error text", "retryPerformed": False})
    return result


assert not (OUTPUT / "asset_inventory.json").exists()
(OUTPUT / "pages").mkdir(parents=True, exist_ok=True)
with ThreadPoolExecutor(max_workers=3) as executor:
    results = list(executor.map(fetch, PAGES))
receipt = {"dateUtc": datetime.now(timezone.utc).isoformat(), "scriptSha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
           "status": "SOURCE_ASSET_RECONNAISSANCE_NOT_APPROVAL", "pages": results, "submittedForms": False,
           "externalMessagesSent": False, "modelOpened": False, "modelChanged": False}
(OUTPUT / "asset_inventory.json").write_text(json.dumps(receipt, indent=2, ensure_ascii=False), encoding="utf-8")
failures = [row for row in results if row["status"] == "CAPTURE_FAILED"]
if failures:
    with (ROOT / "EVIDENCE_ERRORS.md").open("a", encoding="utf-8") as stream:
        stream.write("\n- Candidate public-page asset capture had unresolved retrieval errors on 2026-11-22: " + "; ".join(row["id"]+": "+row["errorType"]+" / "+row["error"] for row in failures) + ". Cause recorded in source_candidates/r01/asset_inventory.json; no retry performed. Continue with captured primary sources; missing pages do not establish product absence or failure. Status: retrieval limitation pending an observed alternative source.\n")
for row in results:
    print(json.dumps({"id": row["id"], "status": row["status"], "bytes": row.get("bytes"), "productNamedCandidates": len(row.get("productNamedCandidates", [])),
                      "archiveCandidates": [asset["url"] for asset in row.get("observedAssets", []) if re.search(r"\.(?:zip|rar|sbsar|blend|obj|mtl)(?:$|[?#])", asset["url"], re.I)],
                      "error": row.get("error")}, ensure_ascii=False), flush=True)
