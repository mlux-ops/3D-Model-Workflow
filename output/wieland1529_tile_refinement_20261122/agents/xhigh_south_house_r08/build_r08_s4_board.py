"""Create an evidence-only comparison board; source photographs are unmodified pixels.

No source files are modified. Images are only downscaled to fit rectangular panels.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from hashlib import sha256
import json

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
SOUTH = ROOT / "wieland_bathroom_continuation_20261122/native/delivery/review/renders/South"
AGENTS = ROOT / "wieland1529_tile_refinement_20261122/agents"
SOURCE = {
    "original_shower": SOUTH / "South-Bath-4-shower.jpg",
    "original_vanity": SOUTH / "South-Bath-4-vanity.jpg",
    "manufacturer_line_beige_panel": AGENTS / "xhigh_material_fidelity_r06/r07_sources/ELM_MARSEILLE_LINE_BEIGE_24x48_WEB_ORIGINAL.jpg",
    "r06_source_board": AGENTS / "xhigh_south_house/R06_SOUTH_BATH4_SOURCE_BOARD.png",
    "r07_source_board": AGENTS / "xhigh_south_house/R07_SOUTH_BATH4_TACTILE_ARCHITECTURE_BOARD.png",
}
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1900, 1560
im = Image.new("RGB", (W, H), "#f3f1eb")
d = ImageDraw.Draw(im)
FONTS = Path("C:/Windows/Fonts")
def font(n, bold=False):
    for name in (["arialbd.ttf", "segoeuib.ttf"] if bold else ["arial.ttf", "segoeui.ttf"]):
        q = FONTS / name
        if q.is_file(): return ImageFont.truetype(str(q), n)
    return ImageFont.load_default()

def txt(pos, string, size=24, color="#1c3934", bold=False):
    d.text(pos, string, font=font(size,bold), fill=color)

def tile_img(key, box):
    src=Image.open(SOURCE[key]).convert("RGB")
    x0,y0,x1,y1=box
    w,h=x1-x0,y1-y0
    scale=min(w/src.width,h/src.height)
    small=src.resize((round(src.width*scale),round(src.height*scale)), Image.Resampling.LANCZOS)
    x=x0+(w-small.width)//2; y=y0+(h-small.height)//2
    im.paste(small,(x,y))
    d.rectangle(box,outline="#b8c3bc",width=2)

d.rectangle((0,0,W,112),fill="#193d35")
txt((47,25),"SOUTH BATH 4   |   R08 FINITE SOURCE DECISION",40,"#ffffff",True)
txt((48,76),"IMMUTABLE SOURCE VIEWS  /  FIRST-PARTY MARKETING PANEL  /  ARCHITECTURAL COMPARISON",20,"#d6e5df")

txt((48,132),"01  EXISTING SHOWER  /  AESTHETIC BENCHMARK",26,bold=True)
tile_img("original_shower",(44,173,824,693))
txt((48,708),"Original r01 CGI: continuous fine near-vertical texture on three wet walls",21)
txt((48,738),"BNX fittings fixed; 4-in point drain on effectively flat source floor",21)

txt((864,132),"02  VANITY / DRY RELATIONSHIP",26,bold=True)
tile_img("original_vanity",(864,173,1855,693))
txt((866,708),"Original r01 CGI: white dry wall, pale basin, timber, Charcoal floor",21)
txt((866,738),"Roccesco faucet and BNX hardware retain exact original relationships",21)

d.line((45,796,1855,796),fill="#a6aaa4",width=2)
txt((48,820),"03  FOUR FINISH DIRECTIONS  /  ARCHITECTURAL STATUS",26,bold=True)
cards=[
 ("ORIGINAL", "Fine vertical-looking continuity", "BEST VISUAL BENCHMARK", "CGI only; Ribbed wet approval unproved"),
 ("R04 CLAY", "Flat Clay; expanded dry/floor idea", "7.250 REVISE", "Physical dry host and pan unresolved"),
 ("R06 CLAY", "Flat Clay wet only; Charcoal kept", "7.125 REVISE", "Too little tactile depth; fixture holds"),
 ("R07 MARSEILLE", "Tactile front / flat Bone returns", "6.725 REVISE", "Actual profile/orientation and corners held"),
]
for i,(title,desc,score,hold) in enumerate(cards):
    x=47+i*455
    d.rounded_rectangle((x,866,x+432,1015),radius=13,fill="#ffffff",outline="#cdd6d0",width=2)
    txt((x+16,882),title,24,bold=True)
    txt((x+16,917),desc,18)
    txt((x+16,949),score,20,"#86543c",True)
    txt((x+16,982),hold,17,"#515957")

txt((48,1040),"04  ELM LINE BEIGE / FIRST-PARTY 2560 x 1280 PANEL",23,bold=True)
tile_img("manufacturer_line_beige_panel",(49,1072,916,1506))
txt((958,1077),"Web panel: fine predominantly horizontal lines in this file.",20)
txt((958,1109),"Not a certified full 24 x 48 factory face or relief section.",20)
txt((958,1152),"R08: HOLD final finish; preserve source tactile rhythm",23,"#86543c",True)
txt((958,1182),"until exact product / wet system / pan evidence is verified.",19)
txt((958,1280),"SOURCE CLASS: WEBSITE PANEL / NOT A FACTORY TILE SCAN",19,"#515957",True)
txt((958,1317),"The horizontal grain here cannot establish the actual",20)
txt((958,1347),"installed line axis, groove section, pitch or depth.",20)
txt((958,1417),"No source photograph has been altered or recolored.",19)

path=OUT/"R08_S4_SOURCE_AUTHENTIC_COMPARISON_BOARD.png"
im.save(path,optimize=True)

def fileinfo(p):
    h=sha256()
    with p.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    with Image.open(p) as pi: dims=list(pi.size)
    return {"source_path":str(p),"sha256":h.hexdigest(),"pixels":dims,"bytes":p.stat().st_size}
receipt={"decision":"HOLD selected material; original CGI remains unapproved visual benchmark",
         "method":"source images independently resized preserving aspect/pixels/colors; no source recolor, texture or construction simulation",
         "inputs":{k:fileinfo(v) for k,v in SOURCE.items()},
         "output":fileinfo(path),
         "source_verification":"SHA256 is local original-byte receipt; no manufacturer full face/lot verification",
         "model_run":False,"self_score":False}
(OUT/"R08_S4_BOARD_RECEIPT.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
print("BOARD",path,"SIZE",im.size,"SHA",receipt["output"]["sha256"])
