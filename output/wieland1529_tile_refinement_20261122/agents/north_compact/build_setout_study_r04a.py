"""Draw exact receipt-derived coordination diagrams; no native model or image edits."""
from pathlib import Path
import hashlib
import json
import pymupdf

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "COMPACT_SETOUT_BASIS.json").read_text(encoding="utf-8"))
OUT = ROOT / "review_r04a"
OUT.mkdir(exist_ok=True)
PDF = ROOT / "SETOUT_STUDY_R04A.pdf"
doc = pymupdf.open()
INK = (0.12, 0.14, 0.13)
MUTED = (0.35, 0.39, 0.36)
LINE = (0.65, 0.69, 0.65)
BG = (0.974, 0.971, 0.958)
LEFT = (0.80, 0.84, 0.77)
RIGHT = (0.88, 0.82, 0.72)
MIRROR = (0.94, 0.96, 0.96)
checks = []

def txt(page, box, text, size=11, bold=False, color=INK, align=0):
    spare = page.insert_textbox(pymupdf.Rect(box), text, fontsize=size, fontname="hebo" if bold else "helv",
                               color=color, lineheight=1.2, align=align)
    checks.append({"page": page.number+1, "spare": spare})
    if spare < -0.01:
        raise ValueError(f"Text overflow page {page.number+1}: {text[:90]}")

def rect(page, box, fill=None, color=LINE, width=0.65, dashed=False):
    page.draw_rect(pymupdf.Rect(box), color=color, fill=fill, width=width, dashes="[3 2]" if dashed else None)

def line(page, a, b, width=0.6, color=LINE):
    page.draw_line(a, b, color=color, width=width)

def header(number, title, sub):
    page = doc.new_page(width=1191, height=842)
    rect(page, (0, 0, 1191, 842), BG, BG, 0)
    txt(page, (32, 25, 1159, 47), "1529 N WIELAND  /  NORTH COMPACT  /  NATIVE COORDINATION SUPPLEMENT r04a", 10, True, MUTED)
    txt(page, (32, 50, 1159, 94), title, 25, True)
    txt(page, (32, 99, 1159, 128), sub, 11)
    line(page, (32, 133), (1159, 133))
    line(page, (32, 778), (1159, 778))
    txt(page, (32, 790, 1075, 826),
        "RAW NATIVE ENVELOPES  |  Diagram colors identify cuts/schemes. Not field dimensions, fabrication drawings, accepted finish extents or purchase quantities.\n"
        "Actual perimeter allowances, kerfs, profiles, mounting assemblies, product QA, native proof and independent review remain open.",
        8.5, color=MUTED)
    txt(page, (1103, 791, 1159, 818), f"{number:02d} / 02", 11, True, MUTED)
    return page

def hdim(page, x0, x1, y, label):
    line(page, (x0, y), (x1, y))
    for x in (x0, x1):
        line(page, (x, y-4), (x, y+4))
    txt(page, (x0-6, y-21, x1+6, y-1), label, 9.5, align=1)

def stock(page, x, y, w, h, strips, panel_h, labels, scale):
    rect(page, (x, y, x+w*scale, y+h*scale), (0.95, 0.95, 0.93))
    cursor = x
    for index, (width, label) in enumerate(zip(strips, labels)):
        rect(page, (cursor, y, cursor+width*scale, y+panel_h*scale),
             LEFT if label.startswith("L") else RIGHT)
        txt(page, (cursor+2, y+12, cursor+width*scale-2, y+38), label, 11, True, align=1)
        cursor += width*scale
    txt(page, (x-4, y+h*scale+7, x+w*scale+4, y+h*scale+29), f"{w:g} x {h:g} mm stock", 9, align=1)

p = header(1, "Lower Powder | preserve the unequal flanks",
           "The two-course study uses actual adjacent-wall planes, retained mirror bounds and shelf-top elevation. All dimensions are millimetres.")
flanks = DATA["powderAboveCounterFlanks"]
left_width, right_width = [flank["widthMm"] for flank in flanks]
fixed = DATA["powderFixedGeometry"]
mirror = fixed["North Powder 2 | 18-inch flush ceiling-height mirror"]["bounds"]
shelf = fixed["North Powder 2 | 1.5-inch Taj Mahal floating shelf"]["bounds"]
vessel = fixed["North Powder 2 | Pietra Grey stone vessel"]["bounds"]
xmax = flanks[0]["rectXZMetres"][1]
xmin = flanks[1]["rectXZMetres"][0]
zmin, zmax = shelf[2][1], mirror[2][1]
scale, dx, dy = 0.22, 155, 185
def px(x):
    return dx+(xmax-x)*1000*scale
def py(z):
    return dy+(zmax-z)*1000*scale
total_w = (xmax-xmin)*1000
for flank, color in zip(flanks, (LEFT, RIGHT)):
    x0, x1, z0, z1 = flank["rectXZMetres"]
    rect(p, (px(x1), py(z1), px(x0), py(z0)), color)
rect(p, (px(mirror[0][1]), py(zmax), px(mirror[0][0]), py(zmin)), MIRROR, INK, 0.9)
seam = DATA["powderCutStockStudy"]["twoEqualCoursesWithInitial2mmJoint"]["jointCentreWorldZ"]
for flank in flanks:
    x0, x1, _, _ = flank["rectXZMetres"]
    line(p, (px(x1), py(seam)), (px(x0), py(seam)), 1.0, INK)
for text, x in (("L1", dx+left_width*scale/2), ("R1", px(mirror[0][0])+right_width*scale/2)):
    txt(p, (x-15, dy+30, x+15, dy+55), text, 12, True, align=1)
for text, x in (("L2", dx+left_width*scale/2), ("R2", px(mirror[0][0])+right_width*scale/2)):
    txt(p, (x-15, py(seam)+30, x+15, py(seam)+55), text, 12, True, align=1)
txt(p, (px(mirror[0][1])+8, 353, px(mirror[0][0])-8, 440),
    "Retained\n457.2 mm\nmirror\nposition fixed", 11, align=1)
rect(p, (px(shelf[0][1]), py(shelf[2][1]), px(shelf[0][0]), py(shelf[2][0])), (0.82, 0.83, 0.80), INK, 0.6, True)
rect(p, (px(vessel[0][1]), py(vessel[2][1]), px(vessel[0][0]), py(vessel[2][0])), None, INK, 0.7, True)
mount_box = (-7.885499954, -7.854499817, -0.465999991, -0.433999985)
rect(p, (px(mount_box[1]), py(mount_box[3]), px(mount_box[0]), py(mount_box[2])), (0.20, 0.22, 0.20), INK)
txt(p, (32, 606, 119, 654), "31 x 32 mm\nsoap-mount\nenvelope", 9.5)
line(p, (119, 630), (px(mount_box[1])-3, py((mount_box[2]+mount_box[3])/2)))
hdim(p, dx, px(mirror[0][1]), 168, f"{left_width:.1f}")
hdim(p, px(mirror[0][1]), px(mirror[0][0]), 168, "457.2")
hdim(p, px(mirror[0][0]), px(xmin), 168, f"{right_width:.1f}")
line(p, (126, dy), (126, py(zmin)))
line(p, (121, dy), (131, dy))
line(p, (121, py(zmin)), (131, py(zmin)))
txt(p, (50, 410, 115, 459), "2,286.0\nraw study\nheight", 10, align=1)
hdim(p, dx, px(xmin), 726, f"{total_w:.1f} between adjacent wall planes")
txt(p, (65, 746, 467, 774), "Viewer-left is X-max. Dashed stone envelopes stay fixed; shelf width is not wall width.", 9.2)

cut = DATA["powderCutStockStudy"]
panel_h = cut["twoEqualCoursesWithInitial2mmJoint"]["rawCutHeightMm"]
txt(p, (510, 148, 1158, 175), "B / Topo: four unique strips can fit one stock face", 15, True)
stock(p, 540, 189, 1200, 1200, [left_width, right_width, left_width, right_width],
      panel_h, ["L1", "R1", "L2", "R2"], 0.195)
txt(p, (809, 188, 1158, 400),
    "Raw panel height: approximately 1,142 mm.\n\n"
    "Combined strip width: 1,162.050 mm.\n"
    "Width remaining for all kerfs and outer trims: 37.950 mm.\n\n"
    "Each panel uses a distinct, non-overlapping region of one genuine 1200 mm face. This is a source/cutting possibility, not an order quantity.\n\n"
    "Actual caliber, usable edges, allowances and calibrated face evidence remain open.", 10.5)
txt(p, (510, 451, 1158, 480), "A / Reed: one pair of strips per course", 15, True)
stock(p, 540, 492, 598, 1198, [left_width, right_width], panel_h, ["L1", "R1"], 0.17)
stock(p, 678, 492, 598, 1198, [left_width, right_width], panel_h, ["L2", "R2"], 0.17)
txt(p, (809, 491, 1158, 708),
    "Two distinct 598 x 1198 mm faces.\n\n"
    "Each pair totals 581.025 mm in width, leaving 16.975 mm for all kerfs and outer trims before perimeter deductions.\n\n"
    "Reeds remain vertical. No rotation, mirroring or invented groove pitch.\n\n"
    "The mirror is effectively flush with the source wall; the actual relief, mortar and soap-mount bearing remain on hold.", 10.5)
txt(p, (510, 738, 1158, 772), "Nesting diagrams show raw panel envelopes. Below-counter/concealed scope, breakage and spares are excluded.", 9.2)

p = header(2, "Bath4 | keep the retained fittings off the joints",
           "Fitting-wall coordination only, viewed toward -Y. Geometry and fixtures stay fixed; the other wet faces require the same accepted datum.")
study = DATA["bath4SetoutStudy"]
mouth = study["mouthXFromExistingReturnEnd"]
lo = study["lowerBackX"]
hi = study["upperBackX"]
step = study["nativeStepZ"]
floor = -1.5240000486373901
top = 0.9452
sc, yy = 0.195, 183
def iz(z):
    return yy+(top-z)*1000*sc
def ix(x, origin):
    return origin+(mouth-x)*1000*sc
contacts = [item for item in study["tileContactEnvelopeCandidates"] if item["side"] == "front"]
for label, origin, color, rowkey in (
    ("A / Bone horizontal", 82, (0.93, 0.92, 0.87), "AHorizontalJointCentresZ"),
    ("B / Clay vertical", 376, (0.84, 0.80, 0.73), "BHorizontalJointCentresZ")
):
    txt(p, (origin-16, 145, origin+232, 173), label, 15, True)
    outline = [(ix(mouth, origin), iz(floor)), (ix(lo, origin), iz(floor)),
               (ix(lo, origin), iz(step)), (ix(hi, origin), iz(step)),
               (ix(hi, origin), iz(top)), (ix(mouth, origin), iz(top))]
    shape = p.new_shape()
    shape.draw_polyline(outline)
    shape.finish(color=INK, fill=color, width=0.8, closePath=True)
    shape.commit()
    for z in study["sharedStepDatumStudy"][rowkey]:
        end = hi if z >= step-0.00001 else lo
        line(p, (ix(mouth, origin), iz(z)), (ix(end, origin), iz(z)), 0.7, INK)
    if label.startswith("B"):
        for x in study["B598mmFullTileCentredOnRetainedHeadArm"]["fieldJointCentresX"]:
            line(p, (ix(x, origin), iz(top)), (ix(x, origin), iz(floor)), 0.7, INK)
    for item in contacts:
        b = item["bounds"]
        rect(p, (ix(b[0][1], origin), iz(b[2][1]), ix(b[0][0], origin), iz(b[2][0])),
             (1, 1, 1), INK, 0.8)
    hdim(p, origin, ix(lo, origin), 693, "984.3 lower span")
txt(p, (66, 714, 310, 772), "1198 mm body spans the fitting wall without a vertical joint. Initial field joints 2 mm.", 10)
txt(p, (360, 714, 612, 772), "598 mm middle tile, with actual end cuts. White boxes are retained front-wall trim envelopes.", 10)

txt(p, (676, 145, 1158, 174), "Conditional controls and checked conflicts", 15, True)
rows = [
    ("Lower / upper fitting span", "984.3 / 958.8 mm"),
    ("Back run between wet-wall planes", "1,098.6 mm"),
    ("Existing source step depth", "25.4 mm"),
    ("B lower end cuts, before allowances", "180.6 / 201.7 mm"),
    ("B upper end cuts, before allowances", "155.2 / 201.7 mm"),
    ("Wall-centered two-column joint", "Crosses 4 retained trim envelopes"),
    ("Full middle-tile grid shown at left", "0 intersections in the 4 checked"),
]
for index, (label, value) in enumerate(rows):
    y = 184+index*39
    if index%2 == 0:
        rect(p, (676, y-3, 1158, y+35), (0.94, 0.94, 0.91), None, 0)
    txt(p, (684, y+4, 938, y+33), label, 9.8)
    txt(p, (944, y+4, 1150, y+33), value, 9.8, True)
txt(p, (676, 474, 1158, 514), "A shared datum at the existing step", 14, True)
txt(p, (676, 510, 1158, 656),
    "Working course heights before perimeter/ledge allowances:\n"
    "A: 424.6 / 598 / 598 / 598 / 242.6 mm.\n"
    "B: 424.6 / 1198 / 842.6 mm.\n\n"
    "The shown horizontal lines also avoid all four checked contact envelopes across the two opposite wet walls. No fixture is moved to obtain that result.\n\n"
    "The existing tile top is a shader appearance limit. This is not a dimensioned construction termination or approval to tile a currently painted ledge.", 10.5)
txt(p, (676, 679, 1158, 765),
    "OPEN: exact finish stops, ledge/return material routing, movement and exposed-edge details, delivered tile caliber, authentic faces and the whole-room native comparison.\n\n"
    "Evidence: COMPACT_SETOUT_BASIS.json and LAYOUT_ADDENDUM_R04A.md. Same original r01 model identity; no model opened or changed.", 10.2)

doc.set_metadata({"title": "North compact - conditional native setout study r04a",
                  "subject": "Receipt-derived geometry and tile-stock study; not field survey or construction release"})
doc.save(PDF, garbage=4, deflate=True)
doc.close()
with pymupdf.open(PDF) as check:
    text_all = "\n".join(page.get_text() for page in check)
    if len(check) != 2 or not all(term in text_all for term in ("352.7", "228.3", "1,142", "984.3", "598", "0 intersections")):
        raise ValueError("Setout PDF readback incomplete")
    for index, page in enumerate(check):
        page.get_pixmap(matrix=pymupdf.Matrix(1.15, 1.15), alpha=False).save(OUT / f"setout_{index+1:02d}.png")
    (OUT / "extracted_text.txt").write_text(text_all, encoding="utf-8")
manifest = {"pdf": PDF.name, "sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
            "basisSha256": hashlib.sha256((ROOT / "COMPACT_SETOUT_BASIS.json").read_bytes()).hexdigest(),
            "pages": 2, "minimumTextSparePoints": min(item["spare"] for item in checks),
            "visualReview": "PENDING", "nativeModelOpenedOrChanged": False}
(OUT / "BUILD_MANIFEST.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print(json.dumps(manifest, indent=2))
