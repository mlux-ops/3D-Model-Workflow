"""Download explicitly identified public research evidence into this role folder."""
from pathlib import Path
from urllib.request import Request, urlopen
import hashlib
import json
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"
SOURCES = [
    ("elm-metra-catalog.pdf", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/6a3c280dfebd4fdaaffba99b_Metra%20PDF_compressed.pdf"),
    ("elm-metra-dust-blue.html", "https://www.elmsurfaces.com/product/metra-dust-blue"),
    ("msi-soreno-ivory.jpg", "https://cdn.msisurfaces.com/images/porcelainceramic/soreno-ivory-porcelain.jpg"),
    ("msi-soreno-taupe.jpg", "https://cdn.msisurfaces.com/images/porcelainceramic/soreno-taupe-porcelain.jpg"),
    ("msi-cordova-avorio.jpg", "https://cdn.msisurfaces.com/images/porcelainceramic/cordova-avorio-porcelain.jpg"),
    ("norm-kolon-bathroom.jpg", "https://normcph.com/wp-content/uploads/2025/03/NormArchitects_PrivatHome_Gentofte_PhotoCredit_JonasBjerrePoulsen_Lowres_21.jpg"),
    ("norm-kent-bathroom.jpg", "https://normcph.com/wp-content/uploads/2024/10/Norm-Architects_KENT-AVENUE_JBP_60-1.jpg"),
    ("norm-no16-bathroom.jpg", "https://normcph.com/wp-content/uploads/2025/09/N0160609-kopier.jpg"),
    ("msi-soreno-commercial-board.pdf", "https://cdn.msisurfaces.com/files/flyers/soreno-commercial-board.pdf"),
    ("elm-metra-dust-blue-swatch.jpg", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/6508c8490fee3dfe750833cf_elm-porcelain-tile-urban-living-dust-blue.jpg"),
    ("elm-metra-sand-swatch.jpg", "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/6508c8490fee3dfe750833c6_elm-porcelain-tile-urban-living-sand.jpg"),
    ("nki-santa-monica-guest-bath.jpg", "https://static.wixstatic.com/media/901240_d49d46008b9a4b17a1ca4bbdd91ecada~mv2.jpg/v1/fit/w_900%2Ch_1049%2Cq_90%2Cenc_avif%2Cquality_auto/901240_d49d46008b9a4b17a1ca4bbdd91ecada~mv2.jpg"),
    ("floisand-magnolia-bath.jpg", "https://images.squarespace-cdn.com/content/v1/634efb809fd81d187fb6e9fa/1790117253203-P323LXFHGCO4HUCIGT8J/b_Magnolia_Bath_2.jpg"),
    ("msi-cordova-commercial-board.pdf", "https://cdn.msisurfaces.com/files/flyers/cordova-commercial-board.pdf"),
    ("msi-cordova-porcelain-flyer.pdf", "https://cdn.msisurfaces.com/files/flyers/cordova-porcelain-flyer.pdf"),
]

def main():
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    receipts = []
    for name, url in SOURCES:
        target = (EVIDENCE / name).resolve()
        if not target.is_relative_to(ROOT):
            raise ValueError("Evidence path outside role folder")
        entry = {"file": str(target.relative_to(ROOT)), "url": url,
                 "accessed_utc": datetime.now(timezone.utc).isoformat()}
        try:
            if target.exists():
                data = target.read_bytes()
                entry["status"] = "existing_preserved"
            else:
                request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urlopen(request, timeout=25) as response:
                    data = response.read()
                    entry["http_status"] = response.status
                    entry["content_type"] = response.headers.get("Content-Type")
                target.write_bytes(data)
                entry["status"] = "downloaded"
            entry["bytes"] = len(data)
            entry["sha256"] = hashlib.sha256(data).hexdigest()
        except Exception as exc:
            entry["status"] = "failed"
            entry["error"] = str(exc)
        receipts.append(entry)
        print(json.dumps(entry, ensure_ascii=False), flush=True)
    (EVIDENCE / "download-receipts.json").write_text(json.dumps(receipts, indent=2), encoding="utf-8")

if __name__ == "__main__":
    main()
