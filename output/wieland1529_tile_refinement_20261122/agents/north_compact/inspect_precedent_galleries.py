"""Inspect photographs on cited designers' project pages; no model work."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urljoin, urlsplit, urlunsplit
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor
import html
import json
import re
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent / "references" / "precedent_galleries"
ROOT.mkdir(parents=True, exist_ok=True)
PAGES = [
    ("norm", "https://normcph.com/project/norm-residence/", "Amaliegade|NormResidence"),
    ("longwood", "https://studioprineas.com.au/project/longwood/", "darlingp|Longwood|longwood"),
    ("vipp", "https://davidthulstrup.com/work/Vipp-chimney-guesthouse", "cdn.sanity.io/images"),
    ("magnolia", "https://www.floisandstudio.com/residential/magnolia", "Magnolia_Bath"),
]

class Images(HTMLParser):
    def __init__(self):
        super().__init__()
        self.images = []
    def handle_starttag(self, tag, attrs):
        if tag.lower() != "img":
            return
        data = dict(attrs)
        url = data.get("data-src") or data.get("src")
        if url:
            self.images.append({"url": url, "alt": data.get("alt", "")})

def download(record):
    path = ROOT / record["file"]
    try:
        if not path.exists():
            with urlopen(Request(record["url"], headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as response:
                data = response.read(12_000_001)
            if len(data) > 12_000_000:
                raise ValueError("Image above bounded source size")
            path.write_bytes(data)
        with Image.open(path) as im:
            record["dimensions"] = list(im.size)
            im.thumbnail((800, 800))
            im.convert("RGB").save(ROOT / (path.stem + "_800.jpg"), quality=90)
        record["status"] = "OK"
    except Exception as exc:
        record["status"] = "ERROR"
        record["error"] = type(exc).__name__ + ": " + str(exc)
    return record

records = []
for label, url, filter_pattern in PAGES:
    page = ROOT / (label + "_source.html")
    if not page.exists():
        with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as response:
            page.write_bytes(response.read(2_000_000))
    parser = Images()
    parser.feed(page.read_text(encoding="utf-8"))
    seen = set()
    selected = []
    for item in parser.images:
        image_url = urljoin(url, html.unescape(item["url"]))
        if not re.search(filter_pattern, image_url, re.I):
            continue
        normalized = re.sub(r"-\d+x\d+(?=\.[a-z]+(?:\?|$))", "", image_url.split("?")[0])
        if normalized in seen:
            continue
        seen.add(normalized)
        if image_url.startswith("https://cdn.sanity.io/"):
            image_url = image_url.split("?")[0] + "?auto=format&fit=max&q=80&w=800"
        selected.append({"project": label, "page": url, "url": image_url, "alt": item["alt"], "file": f"{label}_{len(selected)+1:02d}.jpg"})
    records.extend(selected[:36])

with ThreadPoolExecutor(max_workers=4) as pool:
    records = list(pool.map(download, records))
contacts = []
for label, _, _ in PAGES:
    subset = [r for r in records if r["project"] == label and r["status"] == "OK"]
    for start in range(0, len(subset), 8):
        sheet = Image.new("RGB", (800, 800), "#f3f0e9")
        draw = ImageDraw.Draw(sheet)
        for idx, record in enumerate(subset[start:start+8]):
            x, y = (idx % 4)*200, (idx // 4)*400
            im = Image.open(ROOT / (Path(record["file"]).stem + "_800.jpg")).convert("RGB")
            im.thumbnail((190, 360))
            sheet.paste(im, (x+(200-im.width)//2, y+10))
            draw.text((x+5, y+376), record["file"], fill="#19242b")
        target = ROOT / f"{label}_contact_{start//8+1:02d}.jpg"
        sheet.save(target, quality=91)
        contacts.append(target.name)
(ROOT / "INDEX.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
print(json.dumps({"candidates": len(records), "ok": sum(r["status"] == "OK" for r in records), "errors": [r for r in records if r["status"] != "OK"], "contacts": contacts}, indent=2))
