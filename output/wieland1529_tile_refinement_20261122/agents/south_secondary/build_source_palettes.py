"""Create two working source-palette sheets; preserve all native/source images."""
from pathlib import Path
from datetime import datetime, timezone
from xml.sax.saxutils import escape
import hashlib
import json
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.lib.utils import ImageReader
from PIL import Image
import pymupdf

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
NATIVE = PROJECT / "output" / "wieland_bathroom_continuation_20261122" / "native" / "delivery" / "review"
E = ROOT / "evidence"
OUT = ROOT / "SOUTH_SECONDARY_SOURCE_PALETTES_R03_REVIEW.pdf"
W, H = 1224, 792
INK, MUTED, RULE = map(HexColor, ["#29332F", "#58615A", "#C9CFC8"])
PAPER, HOLD = HexColor("#F8F7F3"), HexColor("#80563C")
styles = {
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=11, leading=14.5, textColor=INK),
    "small": ParagraphStyle("small", fontName="Helvetica", fontSize=9, leading=11.5, textColor=MUTED),
    "hold": ParagraphStyle("hold", fontName="Helvetica-Bold", fontSize=10.5, leading=14, textColor=HOLD),
}
used = {}
def para(c, text, x, top, width, height, style="body"):
    p = Paragraph(escape(text).replace("\n", "<br/>"), styles[style])
    _, ph = p.wrap(width, height)
    if ph > height + 0.1:
        raise ValueError(f"Text exceeds reserved area: {text[:70]} ({ph} > {height})")
    p.drawOn(c, x, top-ph)
    return ph
def img(c, path, x, y, width, height):
    path = Path(path)
    with Image.open(path) as im:
        iw, ih = im.size
    factor = min(width/iw, height/ih)
    dw, dh = iw*factor, ih*factor
    c.drawImage(ImageReader(str(path)), x+(width-dw)/2, y+(height-dh)/2,
                width=dw, height=dh, mask="auto")
    used[str(path)] = {"sha256":hashlib.sha256(path.read_bytes()).hexdigest(), "pixels":[iw,ih]}
def title(c, text, x, y, size=13):
    c.setFont("Helvetica-Bold", size); c.setFillColor(INK); c.drawString(x,y,text)
def card(c, top, x, label, path, detail, url):
    title(c,label,x,top-12,11)
    img(c,path,x,top-119,200,100)
    para(c,detail,x,top-128,210,34,"small")
    c.linkURL(url,(x,top-119,x+200,top-19),relative=0,thickness=0)
def text_card(c, top, x, heading, body):
    title(c,heading,x,top-12,11)
    para(c,body,x,top-38,200,115,"small")
def option(c, top, letter, name, facts, question, cards, middle=None):
    c.setStrokeColor(RULE); c.setLineWidth(.6); c.line(38,top+10,1186,top+10)
    title(c,letter,38,top-22,26)
    para(c,name,38,top-40,125,76)
    for x, label, path, detail, url in cards:
        card(c,top,x,label,path,detail,url)
    if middle:
        text_card(c,top,405,middle[0],middle[1])
    para(c,facts,840,top-5,346,90)
    para(c,question,840,top-101,346,60,"hold")
def heading(c,room,page,holds):
    c.setFillColor(PAPER); c.rect(0,0,W,H,fill=1,stroke=0)
    title(c,f"1529 N WIELAND  /  SOUTH BATH {room}",38,747,27)
    para(c,"r03 source-palette review | 22 November 2026 | Baseline views and product images only",38,727,1000,20,"small")
    title(c,"REVIEW ONLY",1055,751,13)
    for x,sub,folder in [(38,"Retained wet-zone view","renders"),(422,"Retained vanity view","renders-r02")]:
        title(c,sub,x,698,11)
        img(c,NATIVE/folder/"South"/f"South-Bath-{room}-{'shower' if folder=='renders' else 'vanity'}.jpg",x,418,360,270)
    para(c,"Untouched corrected native baseline. These renders do not show a proposed material change.",38,408,744,28,"small")
    title(c,"What this room needs",840,686,16)
    para(c,holds[0],840,663,346,83)
    title(c,"Fixed elements and open evidence",840,558,13)
    para(c,holds[1],840,536,346,126,"small")
    c.setStrokeColor(RULE); c.line(38,31,1186,31)
    para(c,"One face per color/format; no manufactured face-count or non-repeat claim. Product images retain their original aspect ratio. Actual orientation, work size, finish build-up and native appearance remain pending.",38,23,1040,21,"small")
    title(c,f"{page} / 2",1149,14,10)

BLUE="https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-dust-blue"
SAND="https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-sand"
FLOOR="https://www.milestonetiles.com/products/urban-living-24x24-matte-porcelain-tile-in-sand"
JASPER="https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-jasper"
CORDOVA="https://www.msisurfaces.com/porcelain-cordova/avorio/"
c=canvas.Canvas(str(OUT), pagesize=(W,H))
c.setTitle("1529 N Wieland - South secondary r03 source palettes - review only")
c.setAuthor("South secondary design study")
heading(c,2,1,[
"Give the pale vanity a considered backdrop and reduce the current navy grid. A retains blue identity; B tests a continuous deeper mineral field.",
"Keep white fittings, stone, tub, mirror, lights and layout. A places head/controls on a Sand end wall and handshower/support on the blue long wall.\n\nDust Blue 1104437 / 1102472 identity conflict remains. Exact work sizes, full face sets and wall-build-up checks are open. No construction or owner approval."
])
option(c,363,"A","Muted blue\nand Sand",
"Long wet wall: Dust Blue. Both wet ends and complete vanity wall: Sand. Walls 24 x 48, horizontal stack; floor Sand 24 x 24.",
"Judge: intentional blue depth, white-fitting clarity and wet/vanity continuity under the same native light.",
[(180,"Dust Blue | long wet wall",E/"milestone-dust-blue-face04.jpg","Matte, 8 mm; single factory face.\nOrder code unresolved.",BLUE),
 (405,"Sand | ends + vanity wall",E/"milestone-sand-face03.jpg","Matte 24 x 48, 1104433.\nSingle factory face.",SAND),
 (630,"Sand | level floor",E/"milestone-sand-24x24-face09.jpg","Matte 24 x 24, 1104859.\nGenuine square factory face.",FLOOR)])
option(c,192,"B","Mineral greige\nand Sand",
"All wet walls and the complete vanity wall: Jasper 24 x 48, horizontal stack. Sand 24 x 24 floor. Both tile bodies documented as 8 mm.",
"Judge: deeper quiet backdrop without a muddy green cast. Jasper replaces the r02 Soreno proposal.",
[(180,"Jasper | wet + vanity walls",E/"milestone-jasper-face04.jpg","Matte 24 x 48, 1104434.\nSingle factory face; QA pending.",JASPER),
 (630,"Sand | level floor",E/"milestone-sand-24x24-face09.jpg","Matte 24 x 24, 1104859.\nNo proposed shower pan.",FLOOR)],
("One restrained wall family","Jasper's slight olive/greige cast is present in the actual factory image. No recoloring or synthetic veins.\n\n1/8-in design joints: Pewter 5002 on Jasper; Warm Gray 5093 on Sand. Physical sample matches pending."))
c.showPage()
heading(c,3,2,[
"Replace the near-white stripe grid with material depth. A uses horizontal travertine character; B concentrates quiet value contrast at the vanity.",
"Keep chrome fittings, pale stone, white basin, window, lights and modeled alcove tub. Scheduled Delta DT062412 drain remains a configuration conflict.\n\nNo pan designed. Cordova floor use excluded; wet-wall/source conflicts remain. Jasper is a new r03 candidate requiring independent QA. All fixed wall interfaces remain open."
])
option(c,363,"A","Cordova\nand Sand",
"Wet walls and complete vanity wall: Cordova Avorio 24 x 48, horizontal bands. Sand 24 x 24 level floor. 1/8-in Warm Gray design joints.",
"Judge: calm bands and a legible pale vanity. Real full faces and tactile data are still missing.",
[(180,"Cordova Avorio | wall reference",E/"msi-cordova-avorio.jpg","MSI multi-tile marketing image.\nNOT a single tile face or texture set.",CORDOVA),
 (630,"Sand | level floor",E/"milestone-sand-24x24-face09.jpg","Matte 24 x 24, 1104859.\nOutside the retained tub only.",FLOOR)],
("Exact variant remains held","NCORAVO2448-3D: Matte/3D, nominal 3/8 in, rectified.\n\nConflicting tile DCOF values are retained. No paver-value transfer, carved grooves or invented relief. No Cordova floor."))
option(c,192,"B","Sand enclosure;\nJasper vanity wall",
"Wet walls: Sand 24 x 48. Complete bounded vanity wall: Jasper 24 x 48. Long axis vertical for both wall fields; Sand square floor.",
"Judge: clear vanity edge and calmness. Conditional house preference if North Bath 2 carries Cordova.",
[(180,"Sand | wet walls",E/"milestone-sand-face03.jpg","Matte 24 x 48, 1104433.\nProposed vertical panel setting.",SAND),
 (405,"Jasper | full vanity wall",E/"milestone-jasper-face04.jpg","Matte 24 x 48, 1104434.\nProposed vertical panel setting.",JASPER),
 (630,"Sand | level floor",E/"milestone-sand-24x24-face09.jpg","Matte 24 x 24, 1104859.\nGenuine square factory face.",FLOOR)])
c.showPage(); c.save()
pages=[]
with pymupdf.open(OUT) as doc:
    for i,page in enumerate(doc,1):
        pix=page.get_pixmap(matrix=pymupdf.Matrix(1,1),alpha=False)
        png=E/f"south-source-palette-r03-page-{i}.png"
        pix.save(png)
        pages.append({"page":i,"preview":str(png),"words":len(page.get_text().split())})
receipt={"created_utc":datetime.now(timezone.utc).isoformat(),"pdf":str(OUT),
         "sha256":hashlib.sha256(OUT.read_bytes()).hexdigest(),"status":"WORKING_REVIEW_NOT_NATIVE_CANDIDATE",
         "pages":pages,"source_images":used,"source_documents":["SCHEMES.md","SOURCES.md","QA_AND_NATIVE_ADDENDUM_R03.md"],
         "visual_review":"pending"}
(E/"source-palette-r03-receipt.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
print(json.dumps({"pdf":str(OUT),"pages":len(pages),"bytes":OUT.stat().st_size,"sha256":receipt["sha256"],"visual_review":"pending"},indent=2))

