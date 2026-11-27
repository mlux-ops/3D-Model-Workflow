"""R06 source-based plan/elevation review page. No Blender or original edits."""
from pathlib import Path
import hashlib
import json
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = ROOT / "wieland_bathroom_continuation_20261122/native/delivery/review"
EVID = ROOT / "wieland1529_tile_refinement_20261122/agents"
PHOTOS = [
    BASE / "renders/North/North-Bath-2-shower.jpg",
    BASE / "renders-r02/North/North-Bath-2-vanity.jpg",
]
ASSETS = [
    EVID / "south_bath4/evidence/charcoal_swatch.jpg",
    EVID / "north_secondary/evidence/elm_cozy_chalk_review.jpg",
]
EXPECTED = [
    "397c12c39d5e576e2d44e1ae9efbf7e70964ed8e2ec24982b8e00a38c191d5c3",
    "56bcd6be4324a90da21c07d5863b4fbbe78bd0a26e66b8cad515e77539e666de",
]
def hash_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def font(size, bold=False):
    candidates = (
        ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"]
        if bold else ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"]
    )
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default(size=size)

def line(draw, content, x, y, width, size=22, color="#41443E", maxlines=None):
    f = font(size)
    words = content.split()
    acc = ""
    lines = []
    for word in words:
        test = (acc + " " + word).strip()
        if acc and draw.textlength(test, font=f) > width:
            lines.append(acc)
            acc = word
        else:
            acc = test
    if acc:
        lines.append(acc)
    if maxlines and len(lines)>maxlines:
        raise ValueError(f"Text overflows: {content}")
    for t in lines:
        draw.text((x,y),t,fill=color,font=f)
        y += size+9
    return y

def paste(canvas,p,xy,size):
    im=Image.open(p).convert("RGB")
    im=ImageOps.contain(im,size)
    canvas.paste(im,(xy[0]+(size[0]-im.width)//2,xy[1]+(size[1]-im.height)//2))

def main():
    for p,h in zip(PHOTOS,EXPECTED):
        assert hash_file(p)==h,(p,"native hash mismatch")
    for p in ASSETS:
        assert p.exists(),p
    w,h=2100,1570
    bg="#F6F5F1"
    dark="#444846"
    chalk="#E6E0D3"
    clay="#968D7C"
    muted="#71746C"
    orange="#A55235"
    im=Image.new("RGB",(w,h),bg)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,w,12),fill="#536858")
    d.text((62,40),"1529 N WIELAND  /  NORTH BATH 2",font=font(24,True),fill="#536858")
    d.text((62,89),"R06 | Inverted gallery wall",font=font(50,True),fill="#242D2B")
    d.text((1510,65),"SOURCE-BASED DESIGN STUDY",font=font(22,True),fill=orange)
    d.text((1550,102),"NOT A NEW BLENDER RENDER",font=font(19),fill=orange)
    d.line((62,171,2040,171),fill="#C3C6BE",width=2)
    d.text((62,203),"UNCHANGED CORRECTED R01 IMAGES",font=font(24,True),fill=muted)
    paste(im,PHOTOS[0],(62,252),(548,420))
    paste(im,PHOTOS[1],(632,252),(548,420))
    d.text((62,685),"Wet / existing copper + actual recessed niche",font=font(18),fill=muted)
    d.text((632,685),"Vanity / original white basin and backing",font=font(18),fill=muted)
    d.text((1230,203),"VERIFIED SUPPLIER COLOR REFERENCES",font=font(24,True),fill=muted)
    paste(im,ASSETS[0],(1230,252),(370,220))
    paste(im,ASSETS[1],(1656,252),(370,220))
    d.text((1230,480),"Cortar Charcoal Soft",font=font(20,True),fill="#29302E")
    d.text((1230,510),"Square swatch only",font=font(18),fill=muted)
    d.text((1656,480),"Cozy Chalk Natural",font=font(20,True),fill="#29302E")
    d.text((1656,510),"Single source face",font=font(18),fill=muted)
    line(d,"Flat 598 x 1198 x 9mm catalogue body; 2mm analytical grout. Exact supplied code/face library HOLD.",1230,556,820,19,maxlines=2)

    d.line((62,744,2040,744),fill="#C3C6BE",width=2)
    d.text((62,776),"EXISTING ROOM PLANES / MATERIAL ROUTING",font=font(25,True),fill="#28302D")
    # A deliberately schematic U representing true existing face connectivity
    px,py=115,863
    d.line((px,py,px+600,py),fill=chalk,width=40) # BACK wall
    d.line((px+600,py,px+600,py+325),fill=dark,width=40) # shared controls and vanity
    d.line((px,py,px,py+145),fill=chalk,width=40) # low return, only first 48in
    # niche indent in plan; real 88.9mm
    d.rectangle((px+215,py-20,px+433,py+3),fill=bg)
    d.line((px+215,py-17,px+215,py+38),fill=chalk,width=7)
    d.line((px+215,py+38,px+433,py+38),fill=chalk,width=7)
    d.line((px+433,py+38,px+433,py-17),fill=chalk,width=7)
    d.text((px+180,py-65),"real recessed opening",font=font(19),fill="#373D39")
    d.text((px+212,py+64),"88.9mm depth",font=font(18),fill="#555B53")
    d.text((px-22,py+164),"LOW",font=font(18,True),fill="#706C60")
    d.text((px-22,py+192),"48in",font=font(18),fill="#706C60")
    d.text((px+641,py+80),"DARK WET",font=font(19,True),fill=dark)
    d.text((px+641,py+106),"+ VANITY",font=font(19,True),fill=dark)
    d.text((px+641,py+139),"one host",font=font(19),fill=muted)
    d.text((px+25,py+260),"Model-plan relationship only; NOT a clear measured room plan.",font=font(18),fill=muted)

    ex,ey=1055,832
    d.text((ex,ey),"LOW CAP + RECESS / SAME SOURCE DATUM",font=font(24,True),fill="#28302D")
    # Dimensional elevation mini diagram
    ycap=1080
    d.rectangle((ex+30,ycap,ex+240,ycap+114),fill=chalk,outline="#9B978D",width=2)
    d.line((ex+22,ycap,ex+255,ycap),fill="#474D47",width=4)
    d.rectangle((ex+136,ycap-75,ex+164,ycap+75),fill="#CDD1D0",outline=dark,width=3)
    d.line((ex+420,ycap,ex+750,ycap),fill="#4A5C50",width=5)
    d.text((ex+510,ycap-94),"NICHE SILL Z6.502399921",font=font(19,True),fill="#28302D")
    d.text((ex+30,ycap+130),"LOW WALL CAP Z6.502399921",font=font(19,True),fill="#28302D")
    d.text((ex+268,ycap-110),"Ecostat 15757001",font=font(17,True),fill=orange)
    d.text((ex+268,ycap-81),"top +74.8mm",font=font(17,True),fill=orange)
    d.text((ex+268,ycap-53),"above existing cap",font=font(17),fill=orange)
    d.text((ex+415,ycap+34),"457.2mm opening height",font=font(20),fill="#41443E")
    d.text((ex+415,ycap+69),"Horizontal sill / fall HOLD",font=font(20),fill=orange)
    line(d,"Niche back, sill, head and real ends all Cozy Chalk; no decorative stripe. Existing wall/glass/trim stay fixed.",ex,ycap+160,930,19,maxlines=2)

    d.line((62,1378,2040,1378),fill="#C3C6BE",width=2)
    d.text((62,1403),"DARK WALL JOINT STUDY",font=font(20,True),fill="#27302D")
    line(d,"4 vertical balanced 555.4mm body cuts / 2mm grout; horizontal joints Z6.0362 and 7.2362m. The upper joint lies near fixed rail and arm envelopes; bores/gaskets HOLD.",62,1440,1250,19,maxlines=3)
    d.text((1405,1403),"CURRENT RELEASE STATUS",font=font(20,True),fill=orange)
    line(d,"Independent G2/G3 pending. Niche slope, Ecostat bearing, tub identity, genuine faces, finish-plane thickness all HOLD.",1405,1440,612,19,maxlines=3)
    path=HERE/"R06_NORTH_BATH2_SOURCE_DIAGRAM.png"
    im.save(path,optimize=True)
    manifest={
        "type":"R06 source-based editorial diagram; not a rendered product candidate",
        "image":path.name,"sha256":hash_file(path),"size":[w,h],
        "unchanged_native_shower_sha256":EXPECTED[0],
        "unchanged_native_vanity_sha256":EXPECTED[1],
        "supplier_charcoal_reference_sha256":hash_file(ASSETS[0]),
        "supplier_chalk_reference_sha256":hash_file(ASSETS[1]),
        "model_sha256":"76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d",
        "source_evidence_scope":"Existing photos and source polygons; diagram not approved finish mask",
        "complete_construction_or_appearance_pass":False
    }
    (HERE/"R06_NORTH_BATH2_DIAGRAM_RECEIPT.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    print(json.dumps({"image":str(path),"sha256":manifest["sha256"],"baseline_hashes_verified":2},indent=2))

if __name__ == "__main__":
    main()
