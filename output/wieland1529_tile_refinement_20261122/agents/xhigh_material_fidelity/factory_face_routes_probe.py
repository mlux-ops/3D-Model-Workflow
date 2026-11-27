"""Bounded, read-only public first-party asset-route probe.

Only targets preidentified official URLs, searches no unrestricted web space,
does not edit native files or the existing diagnostic ROI contract.
"""

from __future__ import annotations

import concurrent.futures
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urljoin, urlparse

import requests


HERE = Path(__file__).resolve().parent
ROUTES = [
    {"id": "piemme_homey", "url": "https://www.ceramiche-piemme.com/product/homey/"},
    {"id": "piemme_downloads", "url": "https://www.ceramiche-piemme.com/download/"},
    {"id": "elm_cozy_sage", "url": "https://www.elmsurfaces.com/product/cozy-sage"},
    {"id": "floor_decor_capri", "url": "https://www.flooranddecor.com/porcelain-tile/capri-oyster-matte-porcelain-tile-101487718.html"},
    {"id": "milestone_sand", "url": "https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-sand"},
    {"id": "milestone_jasper", "url": "https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-jasper"},
    {"id": "milestone_sand_js", "url": "https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-sand.js"},
    {"id": "milestone_jasper_js", "url": "https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-jasper.js"},
]

PAT = re.compile(
    r"05222|HOMEY|COZY_SAGE|cozy-sage|SAGE_NR_60x120|101487718|capri[-_]?oyster|"
    r"URBANLIVING(?:SAND|JASPER)|UrbanLiving_(?:Sand|Jasper)|urban.?living|"
    r"bim|revit|autocad|texture|download|asset|\.zip(?:\?|$)|\.rar(?:\?|$)|\.rvt(?:\?|$)",
    re.IGNORECASE,
)
ASSET_EXT = re.compile(r"\.(?:zip|rar|7z|pdf|jpg|jpeg|png|webp|rvt|rfa|dwg|dxf|obj|skp|fbx)(?:\?|$)", re.I)
MAX_BODY = 3 * 1024 * 1024


class Links(HTMLParser):
    def __init__(self, base: str):
        super().__init__()
        self.base = base
        self.links: list[dict] = []

    def handle_starttag(self, tag, attrs):
        if tag not in ("a", "img", "source", "link", "meta", "script"):
            return
        attrs_dict = dict(attrs)
        for attr in ("href", "src", "data-src", "srcset", "content"):
            value = attrs_dict.get(attr)
            if not value or value.startswith("data:"):
                continue
            for value_part in value.split(",")[:6] if attr == "srcset" else [value]:
                candidate = value_part.strip().split(" ")[0] if attr == "srcset" else value_part.strip()
                candidate_url = urljoin(self.base, candidate)
                if candidate_url.startswith(("http://", "https://")) and (PAT.search(candidate_url) or (tag == "a" and ASSET_EXT.search(candidate_url))):
                    self.links.append({"tag": tag, "url": candidate_url[:1000]})


def probe(route: dict) -> dict:
    record = {"id": route["id"], "url": route["url"]}
    try:
        response = requests.get(
            route["url"],
            headers={"User-Agent": "Mozilla/5.0 (compatible; public manufacturer media audit)"},
            timeout=(5, 12),
            allow_redirects=True,
            stream=True,
        )
        record.update({"statusCode": response.status_code, "resolved": response.url, "contentType": response.headers.get("Content-Type", "")})
        buffer = bytearray()
        for chunk in response.iter_content(65536):
            buffer.extend(chunk)
            if len(buffer) >= MAX_BODY:
                break
        if response.status_code != 200:
            record["note"] = "No successful public content at this route."
            return record
        if "json" in record["contentType"] or route["id"].endswith("_js"):
            parsed = json.loads(buffer.decode("utf-8"))
            record["jsonIdentity"] = {
                "title": parsed.get("title"), "handle": parsed.get("handle"),
                "vendor": parsed.get("vendor"), "product_type": parsed.get("type"),
            }
            record["allImages"] = sorted(set(parsed.get("images", [])))[:80]
            record["originalImageCount"] = len(set(parsed.get("images", [])))
            record["media"] = [
                {"alt": item.get("alt"), "media_type": item.get("media_type"), "src": item.get("src")}
                for item in parsed.get("media", [])[:40] if isinstance(item, dict)
            ]
        else:
            text = buffer.decode(response.encoding or "utf-8", errors="replace")
            html = Links(response.url)
            html.feed(text)
            unique = list({item["url"]: item for item in html.links}.values())
            record["linkedMedia"] = unique[:90]
            record["linkedMediaCount"] = len(unique)
            record["phraseCounts"] = {
                "face": len(re.findall(r"\bface(s)?\b", text, flags=re.I)),
                "bim": len(re.findall("bim", text, flags=re.I)),
                "download": len(re.findall("download", text, flags=re.I)),
                "05222A": len(re.findall("05222A", text, flags=re.I)),
                "101487718": len(re.findall("101487718", text, flags=re.I)),
            }
    except Exception as exc:
        record["error"] = type(exc).__name__ + ": " + str(exc)[:250]
    return record


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
        records = list(executor.map(probe, ROUTES))
    output = {
        "scope": "Official Piemme, ELM, Floor & Decor and MILEstone identified first-party pages only; no general crawl",
        "routes": records,
    }
    (HERE / "FACTORY_FACE_ROUTE_PROBE.json").write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    for r in records:
        print(json.dumps({
            "id": r["id"], "status": r.get("statusCode"), "error": r.get("error"),
            "contentType": r.get("contentType"),
            "mediaLinks": r.get("linkedMediaCount"),
            "jsonImageCount": r.get("originalImageCount"),
            "jsImages": [str(a)[:110] for a in r.get("allImages", [])[:14]],
            "links": [item["url"][:120] for item in r.get("linkedMedia", [])[:9]],
        }))


if __name__ == "__main__":
    main()
