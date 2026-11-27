"""Build two R03A reference sheets from actual source images; no model edits."""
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
OUTPUT = ROOT / "NORTH_BATHS_VISUAL_BRIEF_R03A.pdf"
W, H = 1224, 792
MARGIN, GAP = 34, 22
COL = (W - 2*MARGIN - 2*GAP) / 3
INK = HexColor("#242A28")
MUTED = HexColor("#666C68")
PAPER = HexColor("#F7F6F2")
RULE = HexColor("#C8CDC5")
ACCENT = HexColor("#526B59")
HOLD = HexColor("#87503A")
styles = {
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=9.8, leading=13.3, textColor=INK),
    "small": ParagraphStyle("small", fontName="Helvetica", fontSize=8.3, leading=10.8, textColor=MUTED),
    "tiny": ParagraphStyle("tiny", fontName="Helvetica", fontSize=7.4, leading=9.4, textColor=MUTED),
    "hold": ParagraphStyle("hold", fontName="Helvetica-Bold", fontSize=9.0, leading=12.0, textColor=HOLD),
}
source_records = {}
crop_records = []

def record(path):
    key = str(path.relative_to(PROJECT))
    if key not in source_records:
        with Image.open(path) as im:
            dims = list(im.size)
        source_records[key] = {"path": key, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "dimensions": dims}

def para(text, x, top, width, max_height, style="body"):
    p = Paragraph(text, styles[style])
    _, height = p.wrap(width, max_height)
    if height > max_height + 0.01:
        raise ValueError("Text block overflows: " + text[:90])
    p.drawOn(c, x, top-height)

def label(text, x, y, size=10, color=ACCENT):
    c.setFillColor(color)
    c.setFont("Helvetica-Bold", size)
    c.drawString(x, y, text)

def picture(path, x, y, width, height, crop=None):
    record(path)
    with Image.open(path) as im:
        iw, ih = im.size
    if crop is None:
        x0, y0, x1, y1 = 0, 0, iw, ih
    else:
        x0, y0, x1, y1 = crop[0]*iw, crop[1]*ih, crop[2]*iw, crop[3]*ih
        crop_records.append({"source":str(path.relative_to(PROJECT)),"fractional_display_window":list(crop),"purpose":"PDF palette display only; not a texture face or body measurement"})
    factor = min(width/(x1-x0), height/(y1-y0))
    dw, dh = (x1-x0)*factor, (y1-y0)*factor
    bx, by = x+(width-dw)/2, y+(height-dh)/2
    c.setFillColor(Color(1,1,1))
    c.rect(x,y,width,height,stroke=0,fill=1)
    c.saveState()
    clip = c.beginPath()
    clip.rect(bx,by,dw,dh)
    c.clipPath(clip,stroke=0,fill=0)
    c.drawImage(ImageReader(str(path)), bx-x0*factor, by-(ih-y1)*factor, iw*factor, ih*factor, mask="auto")
    c.restoreState()

def tile_card(asset, x, y, title, note, crop=None, actual_inches=None):
    tw, th = (144,72) if actual_inches is None else (actual_inches[0]*3,actual_inches[1]*3)
    c.setStrokeColor(RULE)
    c.setLineWidth(0.5)
    c.rect(x,y,144,72,stroke=1,fill=0)
    picture(EVIDENCE/asset,x+(144-tw)/2,y+(72-th)/2,tw,th,crop)
    para("<b>"+escape(title)+"</b><br/>"+note,x,y-8,164,47,"small")

rooms = [
    {
        "number":2,
        "title":"A mineral recess, one continuous backing",
        "hold":"R03A / Source niche and shared wall measured. Soreno withdrawn; Cortar Clay floor retained. Supplied bodies, final clipping, tub identity and trim backing remain held.",
        "baseline":"Actual corrected native wet and vanity views. Retain the pale cabinet, white basin and chrome; preserve the physical niche and all wall/glazing limits.",
        "options":[
            {
                "title":"A / WARM TRAVERTINE + CHALK",
                "subtitle":"Preferred direction for matched comparison",
                "cards":[
                    ("msi_cordova_avorio_review.jpg","BACK / CORDOVA AVORIO","NCORAVO2448-3D<br/>24 x 48 nominal; matte",(95/800,268/800,624/800,532/800),None),
                    ("elm_cozy_chalk_review.jpg","CONTROLS + VANITY / CHALK","05216 / 05216A unresolved<br/>24 x 48 nominal; Natural",None,None),
                ],
                "intent":"Cordova covers the actual back wall, recess and low wet return. Chalk continues across the shared controls/vanity plane, including its wet area. Their color change is at the real back corner. The retained pale vanity and Clay floor anchor the composition.",
                "setout":"Stack horizontal long axes. Cordova joints 3.175 mm; Chalk 3 mm. Source recess is 457.200 mm high and 88.900 mm deep. Visible ends, finish sections and actual body sizes remain open; nominal formats do not prove aligned courses.",
                "risk":"Actual source cap confirms trim projects 74.8 mm above it. Verify backing. Horizontal source sill needs a coordinated wet detail; no wall or fixture change.",
                "reference":("life_house_16b_review.jpg","LIFE HOUSE / GUEST EN-SUITE","John Pawson; Gilbert McCarragher","Transfer the integrated mineral enclosure; preserve Wieland geometry."),
            },
            {
                "title":"B / ONE DOVE FIELD",
                "subtitle":"Quieter pattern; continuous wet/dry finish",
                "cards":[("elm_cozy_dove_review.jpg","WET + DRY / COZY DOVE","05218 / 05218A unresolved<br/>24 x 48 nominal; Natural",None,None)],
                "continuity":"SAME DOVE\nTHROUGH BOTH ZONES",
                "intent":"Use the actual cool grey Dove in the enclosure, niche and complete dry backing plane. The pale cabinet and white basin sit in front; chrome stays reflective. Retained Clay is the single warm floor counterpoint. Do not recolor Dove to make it warmer.",
                "setout":"3 mm tonal grey study joints; 2 mm catalog suggestion. Keep the measured 457.200 x 88.900 mm recess section and fixed controls. Final room clipping, visible niche ends and supplier work size still govern cuts.",
                "risk":"Undertone harmony remains a physical-sample and native-render question. A shower-only image cannot validate the dry-plane relationship.",
                "reference":("sandbjerg_43_review.jpg","SANDBJERG / LARGER SUITE","Norm Architects; Jonas Bjerre-Poulsen","Transfer quiet mineral planes around white fixtures, not its new cabinet."),
            },
        ],
    },
    {
        "number":3,
        "title":"Sage or pale mineral around the wood",
        "hold":"R03A / Actual liners and dry plane measured. Cortar Grey floor and unresolved pan retained. Capri layout is conditional; real faces, bores and finish section remain held.",
        "baseline":"Actual corrected native wet and vanity views. Retain the wood, white basin, Black Onyx, Brushed Black Chrome, point drain and corrected rail as they are.",
        "options":[
            {
                "title":"A / MUTED SAGE",
                "subtitle":"Preferred identity; keep the actual green",
                "cards":[("elm_cozy_sage_review.jpg","WET + DRY / COZY SAGE","05222 / 05222A unresolved<br/>24 x 48 nominal; Natural",None,None)],
                "continuity":"SAME SAGE\nTHROUGH BOTH ZONES",
                "intent":"Broad Sage planes replace the olive vertical grid on the three actual shower liners and bounded vanity wall. Existing wood, white basin and the two dark metals carry the foreground. Grey room floor remains. No extra decorative material or niche.",
                "setout":"3 mm tonal grey-green study joints. Actual tile fields: 1498.600 mm back, 850.901 mm sides, 2764.599 mm high. Cozy actual body remains unknown; no nominal 14/24-inch course schedule. Keep every fitting fixed.",
                "risk":"Dry plane behind faucet is confirmed: 13.507 mm to its box. Extending the wet plane outward leaves only 0.792 mm. Resolve the full finish section.",
                "reference":("magnolia_bath_2_review.jpg","MAGNOLIA / PRIMARY ENSUITE","Floisand Studio; Benjamin Benschneider","Transfer wood/mineral hierarchy and real datums, not its striped mosaic."),
            },
            {
                "title":"B / PALE LIMESTONE + WOOD",
                "subtitle":"Exact Capri alternative replaces Soreno",
                "cards":[("capri_oyster_detail_review.jpg","WET + DRY / CAPRI OYSTER","101487718; matte, 8 mm<br/>Listed body 23.58 x 47.28 in",(88/800,247/800,712/800,559/800),(47.28,23.58))],
                "continuity":"SAME CAPRI\nTHROUGH BOTH ZONES",
                "intent":"A restrained pale limestone-like field lets the retained wood and actual dark fittings become the main expression. Keep Grey floor and unresolved pan visible. Do not add veins, a relief panel or new lighting to make the room distinctive.",
                "setout":"Conditional courses: 420 / 598.932 / 598.932 / 598.932 / 528.753 mm. Back cuts 744.538 mm; side cuts 844.551 mm. Field joints 3.175 mm; perimeter gaps provisionally 3.175 mm. See measured sheet; not fabrication approval.",
                "risk":"One retailer face is not a variation library. Published shower-floor use does not select this tile for the point-drain pan or verify its cut/fall assembly.",
                "reference":("nki_guest_vanity_review.jpg","SANTA MONICA / GUEST BATH","Nancy Iraggi; photographer unlisted","Transfer connected large planes and wood hierarchy, not the blue veining."),
            },
        ],
    },
]
expected = {
    "North-Bath-2-shower.jpg":"397c12c39d5e576e2d44e1ae9efbf7e70964ed8e2ec24982b8e00a38c191d5c3",
    "North-Bath-2-vanity.jpg":"56bcd6be4324a90da21c07d5863b4fbbe78bd0a26e66b8cad515e77539e666de",
    "North-Bath-3-shower.jpg":"5b2735c6292e5ced31ff4e1bf4386c6ebb7cc7753ceeb6d9ddc38af9f0896f66",
    "North-Bath-3-vanity.jpg":"09cb5a2e245c1877b25af9bc55792ac25a7bfabc3f13fb2d59c5f6d408cdbc77",
}
c = canvas.Canvas(str(OUTPUT),pagesize=(W,H))
c.setTitle("1529 N Wieland - North Bath 2 and 3 - R03A revised source comparison")
c.setAuthor("North secondary design study")
for room in rooms:
    c.setFillColor(PAPER)
    c.rect(0,0,W,H,stroke=0,fill=1)
    label("1529 N WIELAND  /  NORTH BATH "+str(room["number"]),MARGIN,H-32,size=11)
    label("R03A  /  22 NOV 2026  /  FOR INDEPENDENT RE-REVIEW",W-390,H-32,size=8.5,color=MUTED)
    c.setFont("Times-Roman",28)
    c.setFillColor(INK)
    c.drawString(MARGIN,H-68,room["title"])
    para(room["hold"],MARGIN,H-89,W-2*MARGIN,28,"hold")
    para("NOT NATIVE CANDIDATE RENDERS. Source cards use comparable nominal 48 x 24 windows at about 1:24 on a full-size print. Digital color is uncalibrated; real work size and face variation are not proved.",MARGIN,H-121,W-2*MARGIN,26,"small")
    c.setStrokeColor(RULE)
    c.line(MARGIN,640,W-MARGIN,640)
    label("OBSERVED BASELINE / RETAINED CONTEXT",MARGIN,622,size=9.6)
    current_paths=[
        NATIVE/"renders"/"North"/("North-Bath-"+str(room["number"])+"-shower.jpg"),
        NATIVE/"renders-r02"/"North"/("North-Bath-"+str(room["number"])+"-vanity.jpg"),
    ]
    for path in current_paths:
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        if digest!=expected[path.name]:
            raise ValueError("Baseline image hash changed: "+str(path))
    picture(current_paths[0],MARGIN,360,COL,245)
    para("Full native wet view; unchanged source.",MARGIN,352,COL,20,"tiny")
    picture(current_paths[1],MARGIN,87,COL,245)
    para(room["baseline"],MARGIN,77,COL,47,"small")
    for j,option in enumerate(room["options"]):
        x=MARGIN+(j+1)*(COL+GAP)
        label(option["title"],x,622,size=9.6)
        para(option["subtitle"],x,612,COL,18,"small")
        for index,card in enumerate(option["cards"]):
            asset,title,note,crop,actual=card
            tile_card(asset,x+index*178,518,title,note,crop,actual)
        if len(option["cards"])==1:
            c.setFillColor(HexColor("#E9ECE5"))
            c.rect(x+178,518,144,72,stroke=0,fill=1)
            para(escape(option["continuity"]).replace("\n","<br/>"),x+190,569,120,37,"small")
        c.setStrokeColor(RULE)
        c.line(x,453,x+COL,453)
        label("MATERIAL RELATIONSHIP",x,437,size=9)
        para(option["intent"],x,424,COL,103)
        label("LAYOUT AND PHYSICAL MODULE",x,310,size=9)
        para(option["setout"],x,297,COL,88)
        para(option["risk"],x,199,COL,54,"hold")
        asset,title,credit,lesson=option["reference"]
        picture(EVIDENCE/asset,x,49,80,88)
        para("<b>"+escape(title)+"</b><br/>"+escape(credit),x+91,135,COL-91,36,"small")
        para(escape(lesson),x+91,91,COL-91,38,"tiny")
    c.setStrokeColor(RULE)
    c.line(MARGIN,29,W-MARGIN,29)
    para("Source crops are palette references only; Cordova comes from a laid arrangement. Built photographs are other designers' work. Exact URLs and open gates: SOURCES.md and REVIEW_RESPONSE.md. Measured evidence and assumptions: R03A_MEASURED_ADDENDUM.md.",MARGIN,22,W-2*MARGIN,15,"tiny")
    c.showPage()
c.save()
doc=pymupdf.open(OUTPUT)
renders=[]
for number,page in enumerate(doc,start=2):
    target=ROOT/("NORTH_BATH_"+str(number)+"_VISUAL_BRIEF_R03A.png")
    page.get_pixmap(matrix=pymupdf.Matrix(1.35,1.35)).save(target)
    renders.append({"file":target.name,"sha256":hashlib.sha256(target.read_bytes()).hexdigest()})
text="\n".join(page.get_text() for page in doc)
required=["NORTH BATH 2","NORTH BATH 3","Soreno withdrawn","Cortar Clay","Cortar Grey","05216","101487718","NOT NATIVE CANDIDATE RENDERS"]
missing=[item for item in required if item not in text]
if missing:
    raise ValueError("Required visible text absent: "+repr(missing))
receipt={
    "revision":"R03A","pdf":OUTPUT.name,"sha256":hashlib.sha256(OUTPUT.read_bytes()).hexdigest(),
    "pages":len(doc),"page_renders":renders,"required_label_check":True,
    "baseline_image_hashes_match":True,"source_images":list(source_records.values()),
    "display_crops":crop_records,"model_files_written":False,
    "status":"PDF built; actual visual page inspection pending; no independent or native appearance pass"
}
(ROOT/"visual_brief_receipt_r03a.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
print(json.dumps({key:receipt[key] for key in ["revision","pdf","sha256","pages","page_renders","required_label_check","baseline_image_hashes_match","model_files_written","status"]}))
doc.close()
