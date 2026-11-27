"""Render source-measurement diagrams and conditional tile layout; no native edits."""
from pathlib import Path
from xml.sax.saxutils import escape
import hashlib
import json
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
import pymupdf

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "evidence" / "R03A_SOURCE_FACES.json"
CALC = ROOT / "CAPRI_SET_OUT_R03A.json"
FIXTURES = ROOT / "setout_inputs_r03.json"
faces = json.loads(SOURCE.read_text(encoding="utf-8"))
calc = json.loads(CALC.read_text(encoding="utf-8"))
fixture_data = json.loads(FIXTURES.read_text(encoding="utf-8"))
digest = lambda path: hashlib.sha256(path.read_bytes()).hexdigest()
assert digest(SOURCE) == calc["source_face_sha256"], "Source face hash changed"
assert calc["capri"]["perimeter_gap_approved"] is False
assert calc["checks"]["body_cuts_fit_listed_stock"]
assert max(abs(calc["checks"][k]) for k in ["height_closure_mm", "back_width_closure_mm", "side_width_closure_mm"]) < 1e-6
targets = {item["id"]: item for item in faces["targets"]}
assert not any(item["acceptedFinishExtent"] for item in faces["targets"])
W, H = 1224, 792
INK = HexColor("#28332F")
MUTED = HexColor("#626D67")
PAPER = HexColor("#F8F7F3")
RULE = HexColor("#C6CCC4")
CORDOVA = HexColor("#9A7653")
CHALK = HexColor("#557A8A")
ALERT = HexColor("#9A5238")
BLUE = HexColor("#3F647D")
FILL = HexColor("#E8E3D6")
styles = {
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10.3, leading=14.2, textColor=INK),
    "small": ParagraphStyle("small", fontName="Helvetica", fontSize=8.8, leading=11.6, textColor=MUTED),
    "hold": ParagraphStyle("hold", fontName="Helvetica-Bold", fontSize=10.1, leading=13.8, textColor=ALERT),
}
OUTPUT = ROOT / "MEASURED_LAYOUT_R03A.pdf"
c = canvas.Canvas(str(OUTPUT), pagesize=(W, H))
c.setTitle("1529 N Wieland - R03A measured source and conditional tile layout")
c.setAuthor("North secondary design study")

def text(value, x, y, size=10, color=INK, bold=False):
    c.setFillColor(color)
    c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
    c.drawString(x, y, value)

def paragraph(value, x, top, width, max_height, style="body"):
    p = Paragraph(value, styles[style])
    _, height = p.wrap(width, max_height)
    if height > max_height + 0.01:
        raise ValueError("Text overflow: " + value[:90])
    p.drawOn(c, x, top-height)

def line(x0, y0, x1, y1, color=INK, width=1, dashed=False):
    c.saveState()
    c.setStrokeColor(color)
    c.setLineWidth(width)
    if dashed:
        c.setDash(4, 3)
    c.line(x0, y0, x1, y1)
    c.restoreState()

def rect(x, y, width, height, stroke=INK, fill=None, dashed=False, weight=0.8):
    c.saveState()
    c.setStrokeColor(stroke)
    c.setLineWidth(weight)
    if fill is not None:
        c.setFillColor(fill)
    if dashed:
        c.setDash(4, 3)
    c.rect(x, y, width, height, stroke=1, fill=int(fill is not None))
    c.restoreState()

def dim_h(x0, x1, y, label, color=MUTED):
    line(x0, y, x1, y, color, 0.7)
    for x in [x0, x1]:
        line(x-3, y-3, x+3, y+3, color, 0.7)
    c.setFillColor(color)
    c.setFont("Helvetica", 9)
    c.drawCentredString((x0+x1)/2, y+6, label)

def dim_v(x, y0, y1, label):
    line(x, y0, x, y1, MUTED, 0.7)
    for y in [y0, y1]:
        line(x-3, y-3, x+3, y+3, MUTED, 0.7)
    c.saveState()
    c.translate(x-9, (y0+y1)/2)
    c.rotate(90)
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 9)
    c.drawCentredString(0, 0, label)
    c.restoreState()

def header(room, title, subtitle):
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    text("1529 N WIELAND  /  NORTH BATH " + str(room), 34, H-32, 11, bold=True)
    text("R03A  /  SOURCE GEOMETRY + CONDITIONAL DESIGN", 825, H-32, 8.5, MUTED, True)
    text(title, 34, H-68, 25)
    paragraph(subtitle, 34, H-86, W-68, 33, "hold")
    line(34, 676, W-34, 676, RULE)

def footer(page):
    line(34, 39, W-34, 39, RULE)
    paragraph("Model dimensions, not field survey. No source mutation or construction release. Exact references: R03A_MEASURED_ADDENDUM.md, SOURCES.md, evidence/R03A_SOURCE_FACES.json and CAPRI_SET_OUT_R03A.json.", 34, 30, W-110, 24, "small")
    text(str(page) + " / 2", W-63, 20, 8.5, MUTED)

header(2, "Measured recess and shared wall govern the finish",
       "N2-A: Cordova on the back/recess and low return; Chalk across the continuous controls/vanity plane. Final room clipping, wet details and trim support remain open.")
text("PROJECTED SOURCE PLANE TRACES", 48, 651, 10, bold=True)
paragraph("Plan projection of selected faces; this is not a verified clear opening or a complete room plan. Colors distinguish proposed finish scope, not actual product color.", 48, 638, 655, 32, "small")
front = targets["N2_copper_back_wall"]
back = targets["N2_niche_back"]
control = targets["N2_controls_and_vanity_wall"]
low = targets["N2_partial_height_wet_face"]
xb = front["originalPolygonBoundsMetres"][0][0]
yf = front["originalPolygonBoundsMetres"][1][0]
sf = 0.34
px = lambda value: 80+(value-xb)*1000*sf
py = lambda value: 555+(value-yf)*1000*sf
front_x = front["originalPolygonBoundsMetres"][0]
back_x = back["originalPolygonBoundsMetres"][0]
back_y = back["originalPolygonBoundsMetres"][1][0]
control_x = control["originalPolygonBoundsMetres"][0][0]
low_x = low["originalPolygonBoundsMetres"][0][0]
low_y = low["originalPolygonBoundsMetres"][1]
line(px(back_x[0]), py(back_y), px(back_x[1]), py(back_y), CORDOVA, 3)
line(px(front_x[0]), py(yf), px(front_x[1]), py(yf), CORDOVA, 1.3, True)
line(px(control_x), 263, px(control_x), py(yf), CHALK, 3)
line(px(low_x), py(low_y[0]), px(low_x), py(low_y[1]), CORDOVA, 3)
dim_h(px(back_x[0]), px(back_x[1]), 607, "1619.250 mm full rear span; not clear opening")
dim_h(px(front_x[0]), px(front_x[1]), 530, "1568.450 mm front-face span")
text("Niche rear", 85, py(back_y)+5, 9, CORDOVA, True)
text("Front plane projection", 85, py(yf)-15, 9, CORDOVA)
paragraph("LOW WET RETURN<br/>Actual height 1219.200 mm<br/>Preserve cap and glazing.", 151, 465, 260, 60, "body")
paragraph("CONTROLS + VANITY<br/>One continuous source plane.<br/>Chalk in wet and dry zones.", 348, 395, 235, 65, "body")
line(555, 365, px(control_x), 365, CHALK, 0.8)
line(px(control_x), py(yf), 676, 575, ALERT, 0.8)
paragraph("Rear overrun<br/>50.800 mm", 637, 571, 78, 33, "small")
paragraph("The selected host faces extend beyond the room/ceiling. Their full source bounds are not an accepted finish mask. Visible niche ends and overlaps still need resolution.", 48, 240, 655, 48, "hold")
paragraph("Source: wall 12459747 front/back/recess; wall 12459687 controls/vanity; wall 15501471 low wet face. Source plane intersections are retained. No tub, fixture, wall or glass alteration is proposed.", 48, 173, 655, 50, "small")
paragraph("Retained floor: Cortar Clay. Tub identity remains unresolved: native Waterworks-named 60 x 32 in versus scheduled Duravit 59 x 29.5 in. Tile actual body sizes, edge section and current supplied codes remain held.", 48, 110, 655, 52, "small")

line(730, 65, 730, 655, RULE)
text("NICHE SECTION / FRONT AT DASHED LINE", 765, 651, 10, bold=True)
niche = faces["niche"]
ns = 0.43
nx, ny = 855, 396
nw = niche["modeledDepthMillimetres"]*ns
nh = niche["modeledClearHeightMillimetres"]*ns
line(nx, ny, nx+nw, ny, CORDOVA, 2)
line(nx, ny+nh, nx+nw, ny+nh, CORDOVA, 2)
line(nx+nw, ny, nx+nw, ny+nh, CORDOVA, 2)
line(nx, ny-10, nx, ny+nh+10, RULE, 0.8, True)
dim_v(819, ny, ny+nh, "457.200 mm clear source height")
dim_h(nx, nx+nw, ny-20, "88.900 mm")
paragraph("Back, sill and head are actual source faces. Queried sill faces are horizontal; a coordinated fall/waterproofing detail is still required.", 929, 582, 260, 98, "body")
paragraph("Full rear width is not the clear opening. Do not infer a jamb cut from an overlapping host bound.", 929, 464, 260, 66, "hold")

text("LOW WALL / VERTICAL ENVELOPE", 765, 343, 10, bold=True)
plate = next(f for f in fixture_data["fixtures"] if f["room"]=="Bath 2" and f["sku"]=="15757001")
floor_z = niche["floorReferenceZMetres"]
cap_z = low["originalPolygonBoundsMetres"][2][1]
zs = 0.17
cap_y = 95+(cap_z-floor_z)*1000*zs
plate_y0 = 95+(plate["bounds_m"][2][0]-floor_z)*1000*zs
plate_y1 = 95+(plate["bounds_m"][2][1]-floor_z)*1000*zs
rect(782, 95, 135, cap_y-95, stroke=RULE, fill=HexColor("#E3E5DF"))
line(770, cap_y, 931, cap_y, INK, 1.1)
rect(865, plate_y0, 26, plate_y1-plate_y0, stroke=BLUE, fill=HexColor("#DBE7EE"), weight=1.3)
line(891, plate_y1, 949, 316, ALERT, 0.8)
paragraph("<b>74.800 mm</b><br/>Trim projects above source cap.", 954, 326, 225, 45, "hold")
paragraph("Ecostat 15757001 source envelope. Supporting section beyond this host remains unverified; do not raise the wall or move the fitting.", 954, 265, 225, 83, "body")
paragraph("Z is scaled. Horizontal spacing/plate width are diagrammatic. No field defect or support solution is asserted.", 954, 164, 225, 63, "small")
footer(1)
c.showPage()

header(3, "Actual liner fields support a conditional Capri layout",
       "N3-B only: listed body 598.932 x 1200.912 mm; 3.175 mm field joints. Perimeter gaps are provisionally 3.175 mm and remain unapproved. All fixtures stay fixed.")
dims = calc["source_plane_dimensions_mm"]
tile = calc["capri"]
scale = 0.17
base_y = 151
positions = [("WEST / FITTINGS", 66, dims["side_width"]), ("BACK", 250, dims["back_width"]), ("EAST", 545, dims["side_width"])]
top_y = base_y+dims["height"]*scale
gap = tile["provisional_perimeter_gap_mm"]
for index, (title, x, width) in enumerate(positions):
    text(title, x, 657, 9.5, bold=True)
    dim_h(x, x+width*scale, 637, f"{width:.3f} mm")
    rect(x, base_y, width*scale, dims["height"]*scale, stroke=INK, weight=1.1)
    for course in tile["courses"]:
        y = base_y+course["bottom_from_source_liner_mm"]*scale
        h = course["body_height_mm"]*scale
        cuts = [(gap, tile["side_body_cut_width_mm"])]
        if index==1:
            cut = tile["back_body_cut_width_mm"]
            cuts = [(gap, cut), (gap+cut+tile["field_joint_mm"], cut)]
        for start, body_width in cuts:
            rect(x+start*scale, y, body_width*scale, h, stroke=RULE, fill=FILL, weight=0.5)
            if index==1:
                c.setFont("Helvetica", 8)
                c.setFillColor(MUTED)
                c.drawCentredString(x+(start+body_width/2)*scale, y+h/2-3, f"{body_width:.1f} x {course['body_height_mm']:.1f}")
    text("+Y" if index!=1 else "+X", x, base_y-15, 8.5, MUTED)
dim_v(47, base_y, top_y, f"{dims['height']:.3f} mm source height")
text("BODY CUTS IN MM / UNTEXTURED DESIGN DIAGRAM", 66, 121, 8.5, MUTED, True)
paragraph("Bottom to top: 420 / 598.932 / 598.932 / 598.932 / 528.753 mm bodies. Back has two 744.538 mm cuts per course; each side has one 844.551 mm cut. Twenty field rectangles are not an order quantity or a face library.", 66, 108, 637, 43, "small")

west = next(t for t in faces["northBath3TilePlanes"] if t["axis"]=="X" and t["normalSign"]==1)
y_min = west["boundsMetres"][1][0]
z_min = dims["bottom_world_z_m"]
selections = [
    ("1", "T755110-BNXLHP + HL75110-BNX", False),
    ("2", "RP71648BNX", False),
    ("3", "88798-BNX", True),
]
for label, sku, dashed in selections:
    f = next(f for f in fixture_data["fixtures"] if f["room"]=="Bath 3" and f["sku"]==sku)
    b = f["bounds_m"]
    x = 66+(b[1][0]-y_min)*1000*scale
    y = base_y+(b[2][0]-z_min)*1000*scale
    width, height = (b[1][1]-b[1][0])*1000*scale, (b[2][1]-b[2][0])*1000*scale
    rect(x, y, width, height, stroke=BLUE, dashed=dashed, weight=1.3)
    text(label, x+width+4, y+height/2-3, 10, BLUE, True)

line(734, 65, 734, 657, RULE)
text("DRY FACE / FAUCET SOURCE CLEARANCE", 764, 657, 10, bold=True)
interfaces = calc["interfaces"]
dx, dy, ds = 790, 558, 9.4
wx = dx+interfaces["n3_existing_liner_offset_from_dry_plane_mm"]*ds
fx = dx+interfaces["n3_faucet_box_to_dry_plane_mm"]*ds
line(dx, dy, dx, dy+52, CHALK, 2)
line(wx, dy, wx, dy+52, CORDOVA, 2)
rect(fx, dy+9, 52, 34, stroke=BLUE, fill=HexColor("#DBE7EE"))
paragraph("Dry source<br/>wall plane", dx-25, 632, 90, 28, "small")
paragraph("Wet liner<br/>plane", wx-51, 632, 83, 28, "small")
paragraph("Faucet<br/>box", fx+10, 632, 63, 28, "small")
dim_h(dx, fx, 543, "13.507 mm plane-to-box")
line((wx+fx)/2, 577, 1004, 589, ALERT, 0.8)
paragraph("<b>0.792 mm</b> remains if the dry finish aligns outward with the wet liner.", 1009, 607, 179, 60, "hold")
paragraph("The dry plane behind the faucet is now verified in the source model. This is not handle sweep, installation clearance or a viable tile/adhesive section. Rail/twin backs already contact the existing dry plane.", 764, 516, 425, 80, "body")

text("CONDITIONAL LAYOUT INPUTS", 764, 416, 10, bold=True)
paragraph("Capri Oyster 101487718; retailer-listed actual body and 8 mm gauge. Supplied caliber still needs verification. Field joint 3.175 mm; every perimeter gap 3.175 mm is a calculation assumption, not a selected movement-joint detail.", 764, 400, 425, 76, "body")
paragraph("Source tile bottom Z5.335999966 m; top Z8.100599289 m. Bottom is 27.400 mm above the pan sample below the valve. Keep base, pan and glazing separate; no pan material or fall layout is selected.", 764, 317, 425, 66, "small")

text("FIXED FITTINGS / ENVELOPES ONLY", 764, 239, 10, bold=True)
paragraph("<b>1 Valve:</b> lower envelope clears the nearest lower field-joint edge by 42.493 mm.<br/><b>2 Arm:</b> upper envelope clears the nearest upper field-joint edge by 162.496 mm.<br/><b>3 Slidebar/hose:</b> dashed overall envelope; fixing holes and gaskets remain unmeasured.", 764, 223, 425, 103, "body")
paragraph("Exact formulas, vertices, hashes and unresolved gates are preserved. No native appearance, material QA, critic score or release approval is self-issued.", 764, 109, 425, 48, "hold")
footer(2)
c.showPage()
c.save()

doc = pymupdf.open(OUTPUT)
assert len(doc)==2
required = ["457.200", "88.900", "74.800", "1498.600", "850.901", "2764.599", "13.507", "0.792", "unapproved", "101487718"]
all_text = "\n".join(page.get_text() for page in doc)
assert all(item in all_text for item in required), "Required measured labels absent"
renders = []
for index, page in enumerate(doc, start=2):
    target = ROOT / f"NORTH_BATH_{index}_MEASURED_LAYOUT_R03A.png"
    page.get_pixmap(matrix=pymupdf.Matrix(1.35, 1.35)).save(target)
    renders.append({"file":target.name, "sha256":digest(target)})
receipt = {
    "revision":"R03A", "pdf":OUTPUT.name, "sha256":digest(OUTPUT),
    "pages":len(doc), "page_renders":renders,
    "source_face_sha256":digest(SOURCE), "calculation_sha256":digest(CALC),
    "fixture_inputs_sha256":digest(FIXTURES),
    "source_finish_extents_accepted":False, "model_files_written":False,
    "conditional_perimeter_gap_approved":False,
    "arithmetic_and_label_checks_passed":True,
    "status":"Built; actual page inspection pending; no independent or assembly pass"
}
(ROOT / "measured_layout_receipt_r03a.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
print(json.dumps({k:receipt[k] for k in ["pdf","sha256","pages","page_renders","arithmetic_and_label_checks_passed","status"]}))
doc.close()
