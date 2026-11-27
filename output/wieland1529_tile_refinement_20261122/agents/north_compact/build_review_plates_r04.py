"""Build source-comparison review plates without changing source images or models."""
from pathlib import Path
import hashlib
import json
import pymupdf

ROOT = Path(__file__).resolve().parent
REF = ROOT / "references"
PROJECT = ROOT.parents[3]
BASE = PROJECT / "output" / "wieland_bathroom_continuation_20261122" / "native" / "delivery" / "review" / "renders" / "North"
OUT = ROOT / "review_r04"
OUT.mkdir(exist_ok=True)
PDF = ROOT / "REVIEW_PLATES_R04.pdf"
PAGE_W, PAGE_H = 1191, 842
INK = (0.12, 0.14, 0.13)
MUTED = (0.36, 0.39, 0.36)
LINE = (0.78, 0.79, 0.75)
BG = (0.97, 0.965, 0.95)
WHITE = (1, 1, 1)
sources = {}
checks = []
doc = pymupdf.open()

def text(page, bounds, value, size=11, bold=False, color=INK):
    box = pymupdf.Rect(bounds)
    spare = page.insert_textbox(box, value, fontsize=size,
                               fontname="hebo" if bold else "helv",
                               color=color, lineheight=1.24)
    checks.append({"page": page.number + 1, "box": list(bounds), "spare": round(spare, 3)})
    if spare < -0.01:
        raise ValueError(f"Text overflow on page {page.number + 1}: {value[:90]}")

def picture(page, bounds, path, source_note):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(path)
    data = path.read_bytes()
    sources[str(path)] = {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "note": source_note}
    page.draw_rect(pymupdf.Rect(bounds), color=None, fill=WHITE)
    page.insert_image(pymupdf.Rect(bounds), stream=data, keep_proportion=True)

def link(page, bounds, label, url):
    text(page, bounds, label, size=9, color=MUTED)
    page.insert_link({"kind": pymupdf.LINK_URI, "from": pymupdf.Rect(bounds), "uri": url})

def page_start(number, title, subtitle):
    page = doc.new_page(width=PAGE_W, height=PAGE_H)
    page.draw_rect(page.rect, color=None, fill=BG)
    text(page, (32, 25, 1158, 44), "1529 N WIELAND  /  NORTH COMPACT BATHROOMS  /  SOURCE REVIEW r04", 10, True, MUTED)
    text(page, (32, 50, 1158, 94), title, 25, True)
    text(page, (32, 97, 1158, 123), subtitle, 11)
    page.draw_line((32, 130), (1159, 130), color=LINE, width=0.7)
    page.draw_line((32, 778), (1159, 778), color=LINE, width=0.7)
    text(page, (32, 790, 1076, 825),
         "INDEPENDENT REVIEW ONLY  |  Original room views and supplier photographs; no candidate native render or installed-color proof.\n"
         "Measured cuts, genuine tile faces/profile, physical samples, technical QA, Deep Research disposition and prime signoff remain pending.",
         8.5, color=MUTED)
    text(page, (1105, 792, 1159, 817), f"{number:02d} / 03", 11, True, MUTED)
    return page

def option_card(page, x, title, image_path, body, image_note, link_label, url):
    width = 550
    page.draw_rect(pymupdf.Rect(x, 490, x + width, 758), color=LINE, fill=WHITE, width=0.7)
    text(page, (x + 16, 505, x + width - 16, 532), title, 15, True)
    picture(page, (x + 16, 542, x + 211, 713), image_path, image_note)
    text(page, (x + 228, 542, x + width - 16, 718), body, 10.4)
    text(page, (x + 16, 718, x + 211, 749), image_note, 8.1, color=MUTED)
    link(page, (x + 228, 727, x + width - 16, 749), link_label, url)

p = page_start(1, "North Bath 4 | one enclosure, two tonal directions",
               "Existing grey wet zone and incomplete dry vanity stay visible. Basin and tub selection remain pending.")
text(p, (32, 142, 579, 163), "EXISTING WET VIEW  /  unchanged r01", 10, True, MUTED)
text(p, (609, 142, 1159, 163), "EXISTING OVERVIEW  /  unchanged r01", 10, True, MUTED)
picture(p, (32, 169, 579, 440), BASE / "North-Bath-4-shower.jpg", "Original r01 render; no image or model edit.")
picture(p, (609, 169, 1159, 440), BASE / "North-Bath-4-overview.jpg", "Original r01 render; incomplete basin/tub selections preserved.")
text(p, (32, 449, 579, 480), "Keep white fittings, recess, upper painted band and existing tile limits. No new tub, pan, drain or niche.", 9.5)
text(p, (609, 449, 1159, 480), "Keep the pale cabinet, toilet, dry walls and Bone floor. Bath4 basin and tub selection pending.", 9.5)
option_card(p, 32, "A  /  Cortar Bone Soft", REF / "cortar_bone.jpg",
            "Pale horizontal enclosure.\n\n"
            "598 x 1198 x 9 mm porcelain; 2 mm initial field joint. Replace existing wet fields only; retain Bone floor and all dry finishes.\n\n"
            "Test: white fittings and cabinet edges must remain legible at the original lighting. The low contrast is an unresolved risk.",
            "Supplier color/grain swatch; not a verified rectangular tile face.",
            "Elm source: Cortar Bone", "https://www.elmsurfaces.com/product/cortar-bone")
option_card(p, 609, "B  /  Cortar Clay Soft  -  preferred test", REF / "cortar_clay.jpg",
            "Complete warm Clay enclosure.\n\n"
            "598 x 1198 x 9 mm porcelain, vertical, throughout existing tiled faces and verified recess returns. One course datum; no accent patch.\n\n"
            "Test: Clay must unify the white wet fittings and pale dry zone in both complete views. Actual cuts and physical color remain open.",
            "Supplier color/grain swatch; not a verified rectangular tile face.",
            "Elm source: Cortar Clay", "https://www.elmsurfaces.com/product/cortar-clay")

p = page_start(2, "North Lower Powder | let the retained stone lead",
               "Preserve the dark vessel, pale floating counter, mirror, black-chrome fittings and corrected holder. Dry feature wall only.")
text(p, (32, 142, 788, 163), "EXISTING VANITY VIEW  /  unchanged r01", 10, True, MUTED)
text(p, (815, 142, 1159, 163), "CORRECTED HOLDER  /  unchanged r01", 10, True, MUTED)
picture(p, (32, 169, 788, 440), BASE / "North-Powder-2-vanity.jpg", "Original r01 render; retained vessel/counter/mirror.")
picture(p, (815, 169, 1159, 440), BASE / "North-Correction-north-5-33.jpg", "Original corrected-holder evidence; solid-wall mount retained.")
text(p, (32, 449, 788, 481), "Two existing tiled mirror flanks only. Native identities: Taj Mahal top / Pietra Grey vessel; physical stone identity remains unverified.", 9.5)
text(p, (815, 449, 1159, 481), "No hardware movement. Soap-dish contact and mirror/stone clearances still need a measured detail.", 9.5)
option_card(p, 32, "A  /  Cortar Bone Reed  -  conditional preference", REF / "cortar_bone_reed.jpg",
            "Pale, fine vertical relief behind the stone.\n\n"
            "598 x 1198 x 9 mm Ductile Relief wall tile. Align horizontal seams across both mirror flanks; retain the existing extent.\n\n"
            "Hold: authentic full face, groove pitch/depth, soap-dish bearing and exposed edges. House allocation of Reed needs prime coordination.",
            "Supplier fragment; direction/color evidence only. No calibrated profile.",
            "Elm source: Bone Reed", "https://www.elmsurfaces.com/product/bone-reed-cortar")
option_card(p, 609, "B  /  Bottega Topo 100308549  -  revised", REF / "bottega_topo_T.jpg",
            "Lighter warm-grey panels, with real mottling.\n\n"
            "Published 1200 x 1200 x 8.5 mm. Cut to actual flanks; 2 mm initial joints. Catalogue grout: Colorstuk Rapid Cemento 100236449.\n\n"
            "Topo replaces archived Antracita. Test dark vessel/faucet separation; reject if mottling competes. No digital recoloring.",
            "Actual Topo product photo includes canvas/bevel; not a ready tile texture.",
            "Porcelanosa source: Topo 47x47", "https://store.porcelanosa.com/us/bottega-topo-47x47")

p = page_start(3, "Built reference lessons | alignment, hierarchy, restraint",
               "Actual designer-published photographs. Transfer the composition lesson; Wieland fixtures, geometry and product truth stay controlling.")
cols = [
    (32, "Magnolia  /  Floisand Studio", "magnolia_03.jpg",
     "Tile courses, fixed stone and cabinetry read as one coordinated room. Transfer the aligned datums and limited palette to Bath4.\n\n"
     "The reference does not establish Wieland dimensions, a basin/tub choice or a wet assembly.\n\n"
     "Photo: Benjamin Benschneider.",
     "floisandstudio.com/residential/magnolia", "https://www.floisandstudio.com/residential/magnolia"),
    (416, "Norm Residence  /  Norm Architects", "norm_17.jpg",
     "A pale rough basin stands forward of quiet dark walls. Wieland has a dark vessel, so its backdrop needs a different value relationship.\n\n"
     "Individual image filename says Amaliegade-Office; project-page/photo metadata remains unresolved.\n\n"
     "Page credits: Karl Tranberg / Jonas Bjerre-Poulsen.",
     "normcph.com/project/norm-residence", "https://normcph.com/project/norm-residence/"),
    (800, "Longwood  /  Studio Prineas", "longwood_12.jpg",
     "A fine pale grid stays secondary to the strong mirror boundary and simple basin. Transfer the hierarchy, not the fixtures or exact tile.\n\n"
     "No precise room dimensions or product identity are inferred.\n\n"
     "Page credits: Chris Warnes / Anthony Geernaert.",
     "studioprineas.com/project/longwood", "https://studioprineas.com.au/project/longwood/"),
]
for x, title, filename, body, label, url in cols:
    text(p, (x, 144, x + 359, 173), title, 15, True)
    picture(p, (x, 184, x + 359, 549), REF / "precedent_galleries" / filename, "Unaltered designer-published photograph; source and hash in SELECTED_PHOTOGRAPHS.json.")
    text(p, (x, 562, x + 359, 735), body, 10.8)
    link(p, (x, 741, x + 359, 765), label, url)

doc.set_metadata({"title": "1529 N Wieland - North compact source review r04",
                  "author": "North compact design review",
                  "subject": "Original room views and actual product/reference photographs; independent review only"})
doc.save(PDF, garbage=4, deflate=True)
doc.close()

with pymupdf.open(PDF) as verified:
    extracted = "\n".join(page.get_text() for page in verified)
    required = ["North Bath 4", "North Lower Powder", "100308549", "100236449", "selection pending", "Amaliegade-Office"]
    missing = [value for value in required if value not in extracted]
    if missing or len(verified) != 3:
        raise ValueError(f"PDF readback mismatch: missing={missing}, pages={len(verified)}")
    for index, page in enumerate(verified):
        page.get_pixmap(matrix=pymupdf.Matrix(1.15, 1.15), alpha=False).save(OUT / f"plate_{index+1:02d}.png")
    (OUT / "extracted_text.txt").write_text(extracted, encoding="utf-8")

manifest = {"pdf": PDF.name, "sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
            "pages": 3, "source_files": sources, "textbox_checks": checks,
            "minimum_spare_points": min(item["spare"] for item in checks),
            "source_images_modified": False, "visual_review": "PENDING"}
(OUT / "BUILD_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(json.dumps({"pdf": str(PDF), "pages": 3, "sha256": manifest["sha256"],
                  "minimum_text_spare_points": manifest["minimum_spare_points"],
                  "sources": len(sources), "visual_review": "PENDING"}, indent=2))
