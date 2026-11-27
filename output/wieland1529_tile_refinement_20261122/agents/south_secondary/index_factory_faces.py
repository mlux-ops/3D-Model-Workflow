"""Index image URLs actually present in the two selected manufacturer pages."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urljoin
from datetime import datetime, timezone
import hashlib
import html
import json
import re

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"
PAGES = {
    "milestone-dust-blue-current": "https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-dust-blue",
    "milestone-sand-current": "https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-sand",
    "milestone-sand-24x24-current": "https://www.milestonetiles.com/products/urban-living-24x24-matte-porcelain-tile-in-sand",
    "milestone-jasper-current": "https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-jasper",
    "msi-soreno-taupe-current": "https://www.msisurfaces.com/porcelain-soreno/taupe/",
    "msi-cordova-avorio-current": "https://www.msisurfaces.com/porcelain-cordova/avorio/",
}
records = []
for name, url in PAGES.items():
    target = EVIDENCE / f"{name}.html"
    row = {"page": url, "checked_utc": datetime.now(timezone.utc).isoformat()}
    try:
        if target.exists():
            data = target.read_bytes()
            row["status"] = "existing_preserved"
        else:
            with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=25) as response:
                data = response.read()
                row["http_status"] = response.status
            target.write_bytes(data)
            row["status"] = "downloaded"
        text = html.unescape(data.decode("utf-8", errors="replace")).replace("\\/", "/")
        urls = re.findall(r'(?:https?:)?//[^"<>\s]+?\.(?:jpg|jpeg|png|webp)(?:\?[^"<>\s]*)?', text, re.I)
        urls += re.findall(r'/cdn/shop/[^"<>\s]+?\.(?:jpg|jpeg|png|webp)(?:\?[^"<>\s]*)?', text, re.I)
        unique = {}
        for image_url in urls:
            normalized = urljoin(url, image_url).split("?")[0]
            unique[normalized] = True
        if not unique:
            raise ValueError("No image URLs parsed; inspect source/index logic before relying on this result")
        row.update(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(), image_urls=list(unique))
    except Exception as exc:
        row.update(status="failed", error=str(exc))
    records.append(row)
    print(json.dumps({**{k:v for k,v in row.items() if k != "image_urls"},
                      "image_url_count": len(row.get("image_urls", [])),
                      "candidate_image_urls": [u for u in row.get("image_urls", [])
                                               if re.search(r"urban|dust.?blue|sand|soreno|cordova", u, re.I)]},
                     ensure_ascii=False), flush=True)
(EVIDENCE / "factory-face-url-index.json").write_text(json.dumps(records, indent=2), encoding="utf-8")

