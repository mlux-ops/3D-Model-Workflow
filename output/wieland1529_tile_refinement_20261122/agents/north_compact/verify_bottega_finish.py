"""Verify Bottega product identity/finish in public manufacturer PDFs; read-only source work."""
from pathlib import Path
from urllib.request import Request, urlopen
import hashlib
import json
import re
import pymupdf

ROOT = Path(__file__).resolve().parent / "references"
SOURCES = [
    ("porcelanosa_ceramic_2026.pdf", "https://storage.googleapis.com/porcelanosa-ecommerce-pro/PO_Ceramic_Book_26.pdf", 35_000_000),
    ("bottega_100307718_technical.pdf", "https://www.porcelanosa.sk/wp-content/uploads/2023/09/FTEC_100307718_20230907_172108_331071075.pdf", 8_000_000),
]
records = []
for name, url, limit in SOURCES:
    target = ROOT / name
    rec = {"file": name, "url": url}
    try:
        if not target.exists():
            with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=35) as response:
                data = response.read(limit + 1)
            if len(data) > limit or not data.startswith(b"%PDF"):
                raise ValueError("Unexpected PDF size or format")
            target.write_bytes(data)
        rec["sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
        rec["bytes"] = target.stat().st_size
        with pymupdf.open(target) as doc:
            texts = [page.get_text() for page in doc]
            selected = [i for i, body in enumerate(texts) if re.search(r"100307718|BOTTEGA", body, re.I)]
            if "technical" in name:
                selected = list(range(len(doc)))
            rec["pages"] = len(doc)
            rec["matching_pages"] = [i + 1 for i in selected]
            excerpts = []
            for i in selected:
                excerpts.append(f"PAGE {i+1}\n{texts[i]}")
                if "technical" in name or "100307718" in texts[i]:
                    page = doc[i]
                    scale = min(1000 / page.rect.width, 1000 / page.rect.height)
                    page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False).save(ROOT / f"{target.stem}_p{i+1:03d}.png")
            (ROOT / f"{target.stem}_matches.txt").write_text("\n\n".join(excerpts), encoding="utf-8")
        rec["status"] = "OK"
    except Exception as exc:
        rec["status"] = "ERROR"
        rec["error"] = f"{type(exc).__name__}: {exc}"
    records.append(rec)
(ROOT / "BOTTEGA_VERIFICATION.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
print(json.dumps(records, indent=2))
