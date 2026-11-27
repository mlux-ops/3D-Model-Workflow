"""Create two draft source-based visual brief pages; no model or source image edits."""
from pathlib import Path
import hashlib
import json
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.utils import ImageReader
from PIL import Image
import pymupdf

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
EVIDENCE = ROOT / "evidence"
NATIVE = PROJECT / "output" / "wieland_bathroom_continuation_20261122" / "native" / "delivery" / "review"
OUTPUT = ROOT / "NORTH_BATHS_VISUAL_BRIEF_R02.pdf"
W, H = 1224, 792
INK = HexColor("#242A28")
MUTED = HexColor("#656B67")
RULE = HexColor("#C7CBC4")
PAPER = HexColor("#F7F6F2")
ACCENT = HexColor("#596B5D")
HOLD = HexColor("#8B5138")
MARGIN = 38
GAP = 22
COL = (W - 2 * MARGIN - 2 * GAP) / 3
STYLES = {
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10, leading=14, textColor=INK, spaceAfter=0),
    "small": ParagraphStyle("small", fontName="Helvetica", fontSize=8.3, leading=11, textColor=MUTED, spaceAfter=0),
    "hold": ParagraphStyle("hold", fontName="Helvetica-Bold", fontSize=9.2, leading=13, textColor=HOLD, spaceAfter=0),
}

def para(text, x, top, width, max_height, style="body"):
    item = Paragraph(text, STYLES[style])
    _, height = item.wrap(width, max_height)
    if height > max_height + 0.01:
        raise ValueError("Text exceeds allocated height: " + text[:70])
    item.drawOn(c, x, top - height)
    return top - height

def label(text, x, y, color=ACCENT, size=10):
    c.setFillColor(color)
    c.setFont("Helvetica-Bold", size)
    c.drawString(x, y, text)

def picture(path, x, y, width, height):
    with Image.open(path) as img:
        iw, ih = img.size
    factor = min(width / iw, height / ih)
    dw, dh = iw * factor, ih * factor
    c.setFillColor(Color(1, 1, 1))
    c.rect(x, y, width, height, stroke=0, fill=1)
    c.drawImage(ImageReader(str(path)), x + (width - dw) / 2, y + (height - dh) / 2, dw, dh, preserveAspectRatio=True, mask="auto")

rooms = [
    {
        "number": 2,
        "title": "A continuous tub enclosure",
        "current": "Orange vertical tile, pale physical niche and a white controls wall fragment the tub composition. The pale vanity lacks a material connection.",
        "keep": "Retain the existing tub, pale cabinet/white basin, chrome fittings, mirrors and light positions. Preserve the recess and partial-height wall/glazing limits.",
        "options": [
            ("A / WARM TRAVERTINE", "Recommended for comparison", "msi_cordova_avorio_review.jpg",
             "MSI Cordova Avorio / NCORAVO2448-3D<br/>24 x 48 nominal / matte / horizontal",
             "Unify measured wet faces and every niche return. Use horizontal grain and balanced cuts; let the actual recess supply depth. Soreno Ivory is proposed for the bounded vanity plane.",
             "3.175 mm tonal joints. MSI swatch is a multi-tile arrangement: palette reference only, not a usable single texture face."),
            ("B / QUIET MINERAL PLASTER", "Distinct lower-pattern alternative", "elm_cozy_dove_review.jpg",
             "ELM Cozy Dove / catalog 05218<br/>60 x 120 cm nominal / Natural Rectified",
             "Use the same continuous enclosure and preserved niche, with cool grey fine clouding. Warm existing floor and chrome provide the counterpoint. Keep the vanity plane subdued.",
             "3 mm tonal joints in study. ELM 05218 / Piemme 05218A supplied-revision identity remains held."),
        ],
        "photos": [
            ("life_house_16b_review.jpg", "LIFE HOUSE / GUEST EN-SUITE", "John Pawson; photo Gilbert McCarragher"),
            ("sandbjerg_43_review.jpg", "SANDBJERG / SUITE", "Norm Architects; photo Jonas Bjerre-Poulsen"),
            ("magnolia_bath_4_review.jpg", "MAGNOLIA / PRIMARY", "Floisand Studio; photo Benjamin Benschneider"),
            ("nki_guest_shower_review.jpg", "SANTA MONICA / GUEST BATH", "Nancy Iraggi; photographer unlisted"),
        ],
        "hold": "DRAFT / NO MATERIAL AUTHORIZATION. All Soreno floors held for contradictory official data. Cozy code revision held. Native tub approximately 60 x 32 differs from scheduled Duravit 59 x 29.5. Niche dimensions and exact wet-face limits pending.",
        "decision": "The choice is expressive mineral grain versus quieter plaster-like clouding. Do not add lighting, alter fixtures or rebuild the niche to make an option succeed.",
    },
    {
        "number": 3,
        "title": "Broad planes around the wood vanity",
        "current": "Olive narrow tiles and pale vertical joints dominate the shower. The plain vanity wall separates the wood cabinet from the wet-zone palette.",
        "keep": "Retain wood cabinet/white basin, actual Black Onyx and Brushed Black Chrome finishes, mirrors, glazing and corrected towel rail. Keep the square point drain.",
        "options": [
            ("A / MUTED SAGE", "Recommended for comparison", "elm_cozy_sage_review.jpg",
             "ELM Cozy Sage / catalog 05222<br/>60 x 120 cm nominal / Natural Rectified",
             "Quiet green-grey planes on the existing shower liners and bounded vanity wall. Horizontal stacked layout reduces the visual grid. Let the retained wood and white basin carry contrast.",
             "3 mm tonal grey-green joints in study. ELM 05222 / Piemme 05222A supplied-revision identity remains held."),
            ("B / PALE LIMESTONE", "Decisive departure from green", "msi_soreno_ivory_review.jpg",
             "MSI Soreno Ivory / NSORIVO2448<br/>24 x 48 nominal / matte / horizontal",
             "Continue pale mineral walls through shower and vanity zone. Wood and dark fittings become the principal accents. Keep real tile joints and avoid fake seamless slab imagery.",
             "3.175 mm ivory joints. Official Low versus V4 variation conflict needs exact-lot proof; swatch is a tiled arrangement."),
        ],
        "photos": [
            ("life_house_17_review.jpg", "LIFE HOUSE / GUEST EN-SUITE", "John Pawson; photo Gilbert McCarragher"),
            ("sandbjerg_43_review.jpg", "SANDBJERG / SUITE", "Norm Architects; photo Jonas Bjerre-Poulsen"),
            ("magnolia_bath_2_review.jpg", "MAGNOLIA / PRIMARY", "Floisand Studio; photo Benjamin Benschneider"),
            ("nki_guest_vanity_review.jpg", "SANTA MONICA / GUEST BATH", "Nancy Iraggi; photographer unlisted"),
        ],
        "hold": "DRAFT / NO MATERIAL AUTHORIZATION. All Soreno floors held; existing room floor/pan retained in initial authorized wall studies. Point-drain pan requires exact product, slope/cut and assembly proof. No invented niche. Cozy code revision held.",
        "decision": "The choice is restrained mineral color versus a pale room shaped by existing wood and metal. Do not use extra lights, new niches or recolored cabinetry to manufacture the improvement.",
    },
]

c = canvas.Canvas(str(OUTPUT), pagesize=(W, H))
c.setTitle("1529 N Wieland - North Bath 2 and Bath 3 - Draft Visual Brief R02")
c.setAuthor("North secondary design study")
for index, room in enumerate(rooms):
    c.setFillColor(PAPER)
    c.rect(0, 0, W, H, stroke=0, fill=1)
    label("1529 N WIELAND  /  NORTH BATH " + str(room["number"]), MARGIN, H-34, size=11)
    c.setFillColor(INK)
    c.setFont("Times-Roman", 28)
    c.drawString(MARGIN, H-70, room["title"])
    label("RESEARCHED DESIGN STUDY  |  REV 02  |  22 NOV 2026", W-405, H-34, MUTED, 8.5)
    para(room["hold"], MARGIN, H-90, W-2*MARGIN, 42, "hold")
    c.setStrokeColor(RULE)
    c.line(MARGIN, H-143, W-MARGIN, H-143)
    y_title = H-164
    label("OBSERVED BASELINE", MARGIN, y_title)
    current_paths = [
        NATIVE / "renders" / "North" / ("North-Bath-" + str(room["number"]) + "-shower.jpg"),
        NATIVE / "renders-r02" / "North" / ("North-Bath-" + str(room["number"]) + "-vanity.jpg"),
    ]
    pw = (COL-8)/2
    for i, path in enumerate(current_paths):
        picture(path, MARGIN+i*(pw+8), H-310, pw, 132)
    para("Actual corrected r01 native views; unchanged source.", MARGIN, H-316, COL, 25, "small")
    para(room["current"], MARGIN, H-349, COL, 64)
    para("<b>Retain:</b> " + room["keep"], MARGIN, H-420, COL, 70)
    for j, option in enumerate(room["options"]):
        x = MARGIN + (j+1)*(COL+GAP)
        title, subtitle, asset, product, intent, caution = option
        label(title, x, y_title)
        para(subtitle, x, y_title-8, COL, 20, "small")
        picture(EVIDENCE/asset, x, H-330, COL, 143)
        para("<b>" + product + "</b>", x, H-341, COL, 36)
        para(intent, x, H-386, COL, 62)
        para(caution, x, H-455, COL, 42, "small")
    c.line(MARGIN, H-509, W-MARGIN, H-509)
    label("BUILT PRECEDENTS  /  TRANSFER MATERIAL HIERARCHY AND JUNCTION DISCIPLINE; RETAIN WIELAND GEOMETRY", MARGIN, H-531, size=9)
    thumb_w = 135
    gap = 14
    x0 = MARGIN
    for i, (asset, title, credit) in enumerate(room["photos"]):
        x = x0 + i*(thumb_w+gap)
        picture(EVIDENCE/asset, x, 64, thumb_w, 180)
        para(title, x, 57, thumb_w, 27, "small")
        para(credit, x, 29, thumb_w, 26, "small")
    x = MARGIN + 4*(thumb_w+gap) + 18
    width = W-MARGIN-x
    label("REVIEW QUESTION", x, 231)
    para(room["decision"], x, 215, width, 73)
    para("<b>Reference photos are built work by other designers, not candidate renders.</b><br/><br/>Exact URLs, product conflicts and local evidence hashes: SOURCES.md and REVIEW_RESPONSE.md.<br/><br/>Next proof: matched native wet/vanity views, joints/niche/corner crops, real face variation, source QA and independent critique.", x, 130, width, 112, "small")
    c.showPage()
c.save()
doc = pymupdf.open(OUTPUT)
page_outputs=[]
for i, page in enumerate(doc):
    target = ROOT / ("NORTH_BATH_" + str(i+2) + "_VISUAL_BRIEF_R02.png")
    page.get_pixmap(matrix=pymupdf.Matrix(1.35,1.35)).save(target)
    page_outputs.append(target.name)
text = "\n".join(page.get_text() for page in doc)
required = ["NORTH BATH 2", "NORTH BATH 3", "NO MATERIAL AUTHORIZATION", "Cozy", "Soreno"]
missing = [item for item in required if item not in text]
if missing:
    raise ValueError("Required visible labels absent from PDF text: " + repr(missing))
receipt = {"file":OUTPUT.name,"sha256":hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),"pages":len(doc),"page_renders":page_outputs,"required_label_check":True,"source_models_modified":False,"status":"draft PDF built; visual page inspection pending"}
(ROOT/"visual_brief_receipt.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
print(json.dumps(receipt))
doc.close()

