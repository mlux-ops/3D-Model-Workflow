"""Read-only inspection of locally preserved first-party R07 Marseille sources."""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

import fitz


HERE = Path(__file__).resolve().parent
SOURCES = HERE / "r07_sources"
PDF = SOURCES / "ELM_MARSEILLE_2026_CATALOG_ORIGINAL.pdf"
JPEG = SOURCES / "ELM_MARSEILLE_LINE_BEIGE_24x48_WEB_ORIGINAL.jpg"
REVIEW = HERE / "r07_review"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> None:
    sys.stdout.reconfigure(errors="backslashreplace")
    for path in (JPEG, PDF):
        print(f"FILE {path.name} bytes={path.stat().st_size} sha256={sha256(path)}")
    from PIL import Image
    with Image.open(JPEG) as im:
        print(f"JPEG format={im.format} dimensions={im.width}x{im.height} mode={im.mode}")

    document = fitz.open(PDF)
    print(f"PDF pages={len(document)} title={document.metadata.get('title')!r}")

    selected = set()
    for index, page in enumerate(document):
        raw = page.get_text(sort=True)
        normalized = " ".join(raw.split())
        hits = [
            term
            for term in (
                "LINE BEIGE",
                "LINE BEIGE 24",
                "LINE SERIES",
                "LINE 24",
                "GROOVE",
                "RELIEF",
                "DEPTH",
                "EDGE",
                "CLEAN",
                "SLIP",
                "APPLICATION",
            )
            if term in normalized.upper()
        ]
        prefix = normalized[:165]
        print(f"PAGE pdf={index + 1:02d} hits={','.join(hits) or '-'} preview={prefix}")
        if (
            "LINE BEIGE" in normalized.upper()
            or "FRAME NEOCLASSICAL BEIGE" in normalized.upper()
            or index in (15, 16, 17, 18, 49, 50, 51, 52)
        ):
            selected.add(index)
            print(f"  MATCH_TEXT: {normalized[:4500]}")

    print(f"SELECTED pdf_pages={[number + 1 for number in sorted(selected)]}")
    if selected:
        REVIEW.mkdir(exist_ok=True)
        for index in sorted(selected):
            page = document[index]
            pixmap = page.get_pixmap(matrix=fitz.Matrix(1.75, 1.75), alpha=False)
            output = REVIEW / f"marseille_pdf_page_{index + 1:02d}.png"
            pixmap.save(output)
            print(f"RENDER pdf_page={index + 1:02d} path={output.name} pixels={pixmap.width}x{pixmap.height}")


if __name__ == "__main__":
    main()
