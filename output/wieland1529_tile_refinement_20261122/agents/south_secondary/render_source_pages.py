"""Render identified manufacturer evidence pages for independent visual readback."""
from pathlib import Path
import sys
import pymupdf as fitz
from PIL import Image

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"
jobs = {"elm-metra-catalog.pdf": [11,28,29,30], "msi-soreno-commercial-board.pdf": [2], "msi-cordova-commercial-board.pdf": [2], "milestone-urban-living-current.pdf": [28,29], "msi-cordova-porcelain-flyer.pdf": [1]}
if len(sys.argv) > 1:
    jobs = {name: pages for name, pages in jobs.items() if name in sys.argv[1:]}
for filename, numbers in jobs.items():
    path = EVIDENCE / filename
    if not path.exists():
        continue
    with fitz.open(path) as doc:
        for number in numbers:
            page = doc[number-1]
            rect = page.rect
            scale = 1600 / rect.width
            pix = page.get_pixmap(matrix=fitz.Matrix(scale,scale), alpha=False)
            im = Image.frombytes("RGB", [pix.width,pix.height],pix.samples)
            for col in range((im.width+799)//800):
                for row in range((im.height+799)//800):
                    tile = im.crop((col*800,row*800,min((col+1)*800,im.width),min((row+1)*800,im.height)))
                    target = EVIDENCE / f"{path.stem}-p{number:02d}-r{row}-c{col}.jpg"
                    tile.save(target, quality=94)
            print(f"Rendered {filename} page {number} as 800px evidence crops",flush=True)
