"""Inspect explicit public Elm pages for product assets; no model or source edits."""
from datetime import datetime, timezone
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen
import json

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "references" / "elm_asset_check_20261122"
DEST.mkdir(exist_ok=True)
PAGES = {
    "collection": "https://www.elmsurfaces.com/product-collection/cortar",
    "bone": "https://www.elmsurfaces.com/product/cortar-bone",
    "clay": "https://www.elmsurfaces.com/product/cortar-clay",
    "bone_reed": "https://www.elmsurfaces.com/product/bone-reed-cortar",
}


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if not value:
                continue
            if key in {"href", "src", "data-src"}:
                self.links.add(value)
            elif key in {"srcset", "data-srcset"}:
                for candidate in value.split(","):
                    parts = candidate.strip().split()
                    if parts:
                        self.links.add(parts[0])


results = []
for name, url in PAGES.items():
    record = {"page": name, "url": url, "checkedUtc": datetime.now(timezone.utc).isoformat()}
    path = DEST / (name + ".html")
    try:
        if path.exists():
            raw = path.read_bytes()
            record["access"] = "existing raw evidence retained"
        else:
            with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as response:
                raw = response.read(5_000_001)
                record.update({"httpStatus": response.status, "responseUrl": response.url,
                               "contentType": response.headers.get("Content-Type")})
            if len(raw) > 5_000_000:
                raise ValueError("Public page exceeds the 5 MB read bound")
            path.write_bytes(raw)
            record["access"] = "downloaded public HTML"
        parser = Links()
        parser.feed(raw.decode("utf-8", errors="replace"))
        links = sorted({urljoin(url, link) for link in parser.links})
        relevant = [link for link in links if "cortar" in link.lower() or "cuit" in link.lower()]
        archives = [link for link in links if Path(urlsplit(link).path).suffix.lower()
                    in {".zip", ".rar", ".7z", ".tif", ".tiff", ".sbsar", ".vrmat", ".skp", ".rfa"}]
        record.update({"status": "OK", "localFile": str(path.relative_to(ROOT)),
                       "bytes": len(raw), "sha256": sha256(raw).hexdigest(),
                       "linkCount": len(links), "relevantLinks": relevant,
                       "linkedArchiveOrMaterialFiles": archives})
    except Exception as exc:
        record.update({"status": "ERROR", "error": type(exc).__name__ + ": " + str(exc)})
    results.append(record)

receipt = {
    "scope": "Four explicit public supplier pages; href/src/srcset only. No external assets downloaded.",
    "limits": "Absence in these page links is not proof that the supplier has no other or unpublished assets.",
    "results": results,
}
(DEST / "ASSET_LINK_RECEIPT.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
print(json.dumps({"pages": [{"page": r["page"], "status": r["status"],
                            "relevantLinks": len(r.get("relevantLinks", [])),
                            "archives": r.get("linkedArchiveOrMaterialFiles", []),
                            "error": r.get("error")} for r in results]}, indent=2))
