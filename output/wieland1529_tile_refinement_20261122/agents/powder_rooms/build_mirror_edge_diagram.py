"""Draw the fixed-mirror interface controls for the two leading flat-tile options."""
from pathlib import Path
import json
import pymupdf

role = Path(__file__).resolve().parent
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="740" viewBox="0 0 1000 740">',
       '<rect width="1000" height="740" fill="#faf8f3"/>']
def text(x, y, value, size=13, weight="normal", color="#292824"):
    from html import escape
    svg.append(f'<text x="{x}" y="{y}" font-family="Helvetica" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(value)}</text>')
def line(x1, y1, x2, y2, color="#747168", width=1, dash=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    svg.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"{extra}/>')
def rect(x, y, w, h, fill, stroke="#747168"):
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="1"/>')
text(35, 35, "POWDER ROOMS | FIXED MIRROR INTERFACE", 23, "bold")
text(35, 62, "D1 / Horizontal section — design controls only. Hidden assembly and joint system remain unverified.", 14)
text(35, 84, "Retain mirror position and visible face F. Do not add the full replacement tile thickness in front of F.", 14)
for i, (title, thickness, color, baseline, delta) in enumerate([
    ("N-PW-A | Espresso", 8.0, "#6b6255", "Haze: published 8 mm / schedule field 8.5 mm", "Tile-only delta: 0 mm / -0.5 mm respectively"),
    ("S-PW-A | Caliza", 11.5, "#d6cbb9", "Earth Lines: published 8.6 mm / schedule field 7 mm", "Tile-only delta: +2.9 mm / +4.5 mm respectively")
]):
    left = 45 + i * 500
    face = 230
    mirror_end = left + 180
    tile_start = mirror_end + 12
    tile_back = face + thickness * 4
    subface = tile_back + 34
    text(left, 125, title, 18, "bold")
    text(left, 148, baseline, 13)
    text(left, 169, delta, 13, "bold")
    text(left + 130, 198, "ROOM SIDE", 11)
    line(left - 10, face, left + 410, face, "#426b78", 1.2, "5 3")
    text(left + 300, face - 12, "F / fixed face", 12, "bold", "#426b78")
    rect(left, face, 180, 24, "#dce7e7")
    text(left + 12, face + 17, "Retained mirror", 12)
    text(left + 8, face + 52, "6 mm modeled envelope", 11)
    text(left + 8, face + 69, "(actual mounting unverified)", 11)
    rect(tile_start, face, 185, thickness * 4, color)
    text(tile_start + 12, face + 22, f"Tile t = {thickness:g} mm", 12, "bold", "#ffffff" if i == 0 else "#292824")
    rect(tile_start, tile_back, 185, 34, "#ece5d7")
    text(tile_start + 12, tile_back + 22, "Adhesive a / TBD", 12)
    rect(tile_start, subface, 185, 35, "#d4d1cb")
    text(tile_start + 12, subface + 23, "Substrate / TBD", 12)
    line(mirror_end, face - 38, mirror_end, face - 5)
    line(tile_start, face - 38, tile_start, face - 5)
    line(mirror_end, face - 30, tile_start, face - 30)
    text(left + 90, face - 48, "3 mm study gap", 12)
    line(left + 398, face, left + 398, subface, "#747168", 1)
    line(left + 392, face, left + 404, face)
    line(left + 392, subface, left + 404, subface)
    text(left + 300, subface + 57, "Required depth = t + a", 12, "bold")
    text(left, 445, "Joint: matched flexible system; product/depth TBD.", 12)
    text(left, 466, "Adhesive and substrate are drawn symbolically.", 12)
    text(left, 487, "No field substrate or assembly fit is established.", 12)
line(35, 520, 965, 520, "#c4bcae")
text(35, 548, "North native face check", 14, "bold")
text(35, 570, "Wall ray and mirror face differ by about 0.004 mm: effectively coplanar within source-model precision.", 13)
text(35, 599, "South native face check — now verified", 14, "bold")
text(35, 621, "Independent wall polygons and mirror face differ by 0.0038 mm; hidden assembly remains unverified.", 13)
text(35, 650, "Relief alternatives need measured peak/valley sections; the flat-tile section above does not establish their profile.", 13)
text(35, 679, "Baseline gauges conflict; neither proves installed thickness. See MIRROR_EDGE_CONTROL.md and r02a evidence.", 12)
text(35, 710, "22 Nov 2026 / r02a / Critic readback, technical assembly, native appearance and prime signoff pending.", 12, "bold")
svg.append("</svg>")
source = role / "MIRROR_EDGE_CONTROL.svg"
source.write_text("\n".join(svg) + "\n", encoding="utf-8")
document = pymupdf.open(source)
page = document[0]
factor = 800 / page.rect.width
pixmap = page.get_pixmap(matrix=pymupdf.Matrix(factor, factor), alpha=False)
preview = role / "MIRROR_EDGE_CONTROL_review.png"
pixmap.save(preview)
document.close()
print(json.dumps({"svg": source.name, "preview": preview.name, "status": "rendered; visual review required"}))

