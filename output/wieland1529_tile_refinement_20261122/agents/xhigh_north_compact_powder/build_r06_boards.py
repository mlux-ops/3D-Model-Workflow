"""Source-based R06 architectural review boards. No source images or models edited.

Two Bath4 and two Lower Powder boards. Original r01 room images appear unchanged
in photo frames. Tile material photographs are manufacturer single-face references.
The elevations are geometry-derived conceptual drawings, never native after renders.
"""

from __future__ import annotations

from pathlib import Path
from hashlib import sha256
import json
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[2] / "wieland_bathroom_continuation_20261122/native/delivery/review/renders/North"
ASSETS = HERE / "r06_sources"
OUT = {
    "N4_01": HERE / "R06_N4_BOARD_01_WET_VOLUME.png",
    "N4_02": HERE / "R06_N4_BOARD_02_DRY_AND_STEP.png",
    "LP_01": HERE / "R06_LP_BOARD_01_OBJECT_AND_MATERIAL.png",
    "LP_02": HERE / "R06_LP_BOARD_02_EDGE_AND_CUT.png",
}
SOURCES = {
    "wet": (SOURCE / "North-Bath-4-shower.jpg", "c25c2f47afca022b00e3dd2e5352376c76a4a83680bc42a821ef3026dd2c40fe"),
    "dry": (SOURCE / "North-Bath-4-overview.jpg", "25381030f022c3df5a75e5643f7275047fb9e73cdfd370f52a23a1855bcbd131"),
    "powder": (SOURCE / "North-Powder-2-vanity.jpg", "7cc5b37eeef9ce0f99716df1b44ac34516a8055939fcd38ccf3dbfe9248bb907"),
    "holder": (SOURCE / "North-Correction-north-5-33.jpg", "623ae07fc283bbec7fe8e5a7dea7eee72a4d3c0445d24c3aa5b5e46ae76dcf18"),
}
PRODUCTS = {
    "Dust Blue": ASSETS / "dust_blue_manufacturer_mat24x48.jpg",
    "Mist Grey": ASSETS / "mist_grey_manufacturer_mat24x48.jpg",
}

W, H = 2400, 1470
BG = "#f5f3ee"
WHITE = "#ffffff"
INK = "#262b2b"
MUTED = "#686f6c"
HAIR = "#c7c6be"
BLUE = "#83909d"
GREY = "#a3a1a2"
STONE = "#e4dfd4"
DARK = "#28292a"
METAL = "#484b4e"
WARM = "#b0a69b"


def h(p):
    d = sha256()
    with p.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            d.update(block)
    return d.hexdigest()


def font(size, bold=False):
    for fn in (
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ):
        if Path(fn).exists():
            return ImageFont.truetype(fn, size)
    return ImageFont.load_default()


def txt(d, x, y, s, sz=24, bold=False, col=INK, maxw=None):
    f = font(sz, bold)
    yy = y
    for para in s.split("\n"):
        words, line = para.split(), ""
        if not words:
            yy += int(sz * 1.2)
        for w in words:
            test = (line+" "+w).strip()
            if line and maxw and d.textbbox((0, 0), test, font=f)[2] > maxw:
                d.text((int(x), int(yy)), line, font=f, fill=col)
                yy += int(sz * 1.34)
                line = w
            else:
                line = test
        if line:
            d.text((int(x), int(yy)), line, font=f, fill=col)
            yy += int(sz * 1.34)
    return yy


def pbox(d, rect, title):
    d.rounded_rectangle(rect, radius=16, fill=WHITE, outline=HAIR, width=2)
    txt(d, rect[0]+23, rect[1]+22, title, 27, True)
    d.line((rect[0]+22,rect[1]+69,rect[2]-22,rect[1]+69), fill=HAIR, width=2)


def photo(b, f, rect):
    x, y, w, hh = rect
    im = Image.open(f).convert("RGB")
    im = ImageOps.contain(im, (w, hh), Image.Resampling.LANCZOS)
    x += (w-im.width)//2
    y += (hh-im.height)//2
    b.paste(im, (x,y))
    ImageDraw.Draw(b).rectangle((x,y,x+im.width,y+im.height),outline=HAIR,width=2)
    return im.size


def base(num, title, desc):
    b=Image.new("RGB",(W,H),BG)
    d=ImageDraw.Draw(b)
    d.rectangle((0,0,W,14),fill=INK)
    txt(d,60,44,"1529 N WIELAND   /   NORTH R06 ARCHITECTURAL CHALLENGERS",23,True,MUTED)
    txt(d,60,84,title,47,True)
    txt(d,60,152,desc,22,False,MUTED)
    d.line((60,212,2340,212),fill=HAIR,width=3)
    d.line((60,1368,2340,1368),fill=HAIR,width=2)
    txt(d,60,1390,"ORIGINAL r01 PHOTOS + OFFICIAL PRODUCT REFERENCES + CONDITIONAL DRAWINGS",20,True,MUTED)
    txt(d,60,1422,"NOT A BLENDER AFTER IMAGE  /  NOT A SUPPLIED MULTI-FACE TEXTURE  /  NOT AN INSTALLED OR APPROVED CONDITION",20,True,INK)
    txt(d,2240,1402,f"{num:02d}/04",23,True)
    return b,d


def bath4_elev(d, x, y, scale=0.45, variant="front"):
    """True step and nominal course labels, schematic wet polygons only."""
    Hh=2400*scale
    lower=984.3*scale
    upper=958.8*scale
    step=25.4*scale
    floor=y+Hh
    limit=y
    # One wall visible width changes at step; valid room face mask remains held.
    zy= floor - (0.1016-(-1.524))*1000*scale
    d.polygon([(x+lower,y),(x+lower,zy),(x+lower+step,zy),(x+lower+step,floor),
               (x,floor),(x,y)],fill=BLUE,outline=INK)
    d.line((x,zy,x+lower+step,zy),fill="#d4d7d9",width=3)
    # Two conditional joint Z levels, not claimed as a verified 2D intersection.
    for z in (-1.120775,0.1016):
        liney=floor-(z+1.524)*1000*scale
        d.line((x,liney,x+upper if liney<zy else x+lower+step,liney), fill="#d6dade",width=3)
    d.rectangle((x,y-48,x+upper,y-9),fill="#f0efeb",outline=HAIR,width=2)
    txt(d,x+6,y-80,"PAINTED TOP BAND RETAINED",18,True,MUTED)
    txt(d,x+18,y+44,"MATTE DUST BLUE",24,True,WHITE)
    txt(d,x+18,y+78,"one cool portal",21,False,WHITE)
    # Fixed white shower head and hand shower placeholders, not geometry changes
    circ=(x+lower*.55,y+Hh*.30)
    d.ellipse((circ[0]-25,circ[1]-25,circ[0]+25,circ[1]+25),fill=WHITE,outline="#e4e5e4",width=3)
    d.ellipse((x+lower*.45,y+Hh*.66,x+lower*.45+35,y+Hh*.66+35),fill=WHITE)
    d.line((x+lower*.45+18,y+Hh*.66+35,x+lower*.45+18,floor-40), fill=WHITE,width=9)
    txt(d,x+lower+30,zy-25,"25.4mm STEP",19,True)
    txt(d,x+lower+30,zy+8,"Z +0.1016m",18)
    txt(d,x-5,floor+28,"984.3 mm lower / 958.8 mm upper",21,True)
    txt(d,x-5,floor+60,"Only actual previously tiled wet faces",20,False,MUTED)


def lower_elev(d,x,y,scale=0.37,with_contacts=True):
    left=352.695465*scale
    mirror=457.2*scale
    right=228.329659*scale
    high=2286*scale
    Ww=left+mirror+right
    d.rectangle((x,y,x+Ww,y+high),fill=GREY,outline=INK,width=3)
    # One tentative horizontal joint across two *separate* panels.
    jy=y+high/2
    d.line((x,jy,x+left,jy),fill="#d8d8d8",width=3)
    d.line((x+left+mirror,jy,x+Ww,jy),fill="#d8d8d8",width=3)
    d.rectangle((x+left,y,x+left+mirror,y+high),fill="#dbdddc",outline="#626b6b",width=3)
    # Ghosted reflected vessel and toilet, no separate second basin.
    d.rounded_rectangle((x+left+40,y+high-165,x+left+mirror-35,y+high-119),radius=9,outline="#717978",width=3)
    txt(d,x+left+14,y+28,"REFLECTION",18,True,"#636c6d")
    d.line((x-14,y+high,x+Ww+14,y+high),fill=STONE,width=14)
    d.line((x-14,y+high+9,x+Ww+14,y+high+9),fill="#a3a19d",width=5)
    # Actual one vessel and retained black metal
    d.rounded_rectangle((x+left+mirror/2-90,y+high-51,x+left+mirror/2+90,y+high+2),
                        radius=12,fill=DARK,outline="#c1b4a0",width=2)
    d.line((x+left+mirror/2-54,y+high-29,x+left+mirror/2+55,y+high-25),fill="#ded7c9",width=5)
    cx=x+left+mirror/2
    d.line((cx,y+high-140,cx,y+high-55),fill=METAL,width=10)
    d.line((cx,y+high-139,cx+35,y+high-139),fill=METAL,width=10)
    if with_contacts:
        # Original soap mount near viewer-left field is a marker and bearing hold.
        xx=x+left*.53
        d.ellipse((xx-9,y+high*.62-9,xx+9,y+high*.62+9),fill=WHITE,outline=METAL,width=3)
        txt(d,xx+18,y+high*.62-18,"SOAP MOUNT",18,True,INK)
    for start,width,lab in [(x,left,"352.695"),(x+left,mirror,"457.200"),(x+left+mirror,right,"228.330")]:
        txt(d,start+5,y-32,lab,18,True)
    txt(d,x+10,y+high+35,"2286 mm above shelf  /  one field joint",20,True)
    txt(d,x+10,y+high+65,"Mirror face and original soap mounting HOLD",19,False,MUTED)


def board_n4_01():
    b,d=base(1,"NORTH BATH 4  /  COOL MINERAL PORTAL","R06-C | one Dust Blue wet enclosure | original white fixtures / Bone floor retained")
    pbox(d,(50,247,738,1328),"01  IMMUTABLE WET SOURCE")
    pbox(d,(760,247,1588,1328),"02  STUDY SETOUT / REAL STEP")
    pbox(d,(1609,247,2350,1328),"03  FACTORY DUST BLUE")
    photo(b,SOURCES["wet"][0],(78,345,632,474))
    txt(d,81,836,"UNCHANGED r01 / current charcoal grid",21,True)
    txt(d,81,891,"The existing head, valve, handshower and actual stepped wet wall are the entire visual hierarchy. White forms become clearer against moderate blue-grey.",22,maxw=625)
    txt(d,81,1111,"Retain existing upper painted band, shower geometry, fixture bodies, stone, dry area and level floor.",22,maxw=625,col=MUTED)
    bath4_elev(d,860,412,0.27)
    txt(d,796,1227,"Conditional 609.6 x 1219.2 mm vertical tile; provisional 3.175mm field joint; actual wet polygons require native mask.",20,maxw=750,col=MUTED)
    photo(b,PRODUCTS["Dust Blue"],(1636,345,686,348))
    txt(d,1635,718,"MILEstone Urban Living / Elm Metra",25,True)
    txt(d,1635,765,"Dust Blue 24 x 48 Matte / 8 mm",23)
    txt(d,1635,804,"Current SKU 1104437",24,True)
    txt(d,1635,841,"Historic code 1102472 / alias HOLD",21,col=MUTED)
    txt(d,1635,912,"One official source photograph. No proven multi-face maps. No calibrated current-lot appearance.",22,maxw=652)
    txt(d,1635,1063,"CONSTRUCTION HOLD",23,True)
    txt(d,1635,1108,"Wet wall waterproofing, four flange contacts, physical substrate and missing bathing configuration remain unresolved.",22,maxw=652,col=MUTED)
    b.save(OUT["N4_01"],optimize=True)


def board_n4_02():
    b,d=base(2,"NORTH BATH 4  /  STEP AND DRY-ROOM TRUTH","R06-C | no invented basin, tub, pan, cavity or ceiling tile")
    pbox(d,(50,247,820,1328),"01  ORIGINAL DRY OVERVIEW")
    pbox(d,(845,247,1625,1328),"02  ORIGINAL WET DETAIL")
    pbox(d,(1650,247,2350,1328),"03  CONTROLLED INTERFACES")
    photo(b,SOURCES["dry"][0],(77,346,718,529))
    txt(d,80,912,"The block remains an unselected vanity/basin condition; the toilet, dry paint and floor are unchanged.",22,maxw=706)
    txt(d,80,1050,"OWNER / PRIME HOLD",23,True)
    txt(d,80,1096,"Bath4 bathing program, basin/tub selection and any shower pan/falls remain unresolved. Do not conceal this in the full-room review.",21,maxw=695,col=MUTED)
    photo(b,SOURCES["wet"][0],(873,346,724,529))
    txt(d,875,915,"Actual 25.4mm stepped upper return and painted boundary control the material stop.",23,maxw=695)
    txt(d,875,1076,"Wall-normal, top-of-step and niche/ledge materials must be confirmed per source polygon; tile cannot be projected across a guessed horizontal cap.",21,maxw=695,col=MUTED)
    # Section detail: fixed native flange, finish plane, unknown adhesive depth
    d.rectangle((1709,375,1742,780),fill=BLUE,outline=INK,width=2)
    d.line((1742,368,1742,799),fill=METAL,width=6)
    d.ellipse((1715,500,1790,575),fill=WHITE,outline=METAL,width=3)
    d.rectangle((1692,810,2228,878),fill="#edece8",outline=HAIR,width=2)
    txt(d,1814,400,"FIXED FACE F",23,True)
    txt(d,1814,446,"Tile 8mm + setting bed",20)
    txt(d,1814,482,"require real depth behind F.",20,maxw=395)
    txt(d,1692,913,"Existing flange offsets",22,True)
    txt(d,1692,953,"0 to 0.420 mm modeled",23,True)
    txt(d,1692,1009,"No proven 8mm overlay, wall recess or penetration detail. Original flange, shower fittings and all room positions remain fixed.",21,maxw=605,col=MUTED)
    txt(d,1692,1205,"SOURCE STEP = 25.4mm / Z +0.1016m",20,True)
    b.save(OUT["N4_02"],optimize=True)


def board_lp_01():
    b,d=base(3,"NORTH LOWER POWDER  /  STONE-FIRST MINERAL","R06-D | Mist Grey matte 24 x 48, limited to two actual dry mirror flanks")
    pbox(d,(50,247,775,1328),"01  UNCHANGED STONE ROOM")
    pbox(d,(796,247,1653,1328),"02  REAL ASYMMETRIC ELEVATION")
    pbox(d,(1674,247,2350,1328),"03  MIST GREY FACTORY")
    photo(b,SOURCES["powder"][0],(76,345,671,504))
    txt(d,80,869,"ONE real vessel + ONE reflection in mirror",22,True)
    txt(d,80,917,"The original dark figured Pietra Grey, pale quartzite shelf, black-chrome faucet and wall soap dish stay exactly where they are.",22,maxw=640)
    txt(d,80,1143,"The former grey 6x6 gridded flanks compete with the stone figure. New lower-contrast panels are intentionally quiet.",21,maxw=640,col=MUTED)
    lower_elev(d,930,355,0.325)
    txt(d,835,1253,"One conditional center horizontal joint, two distinct flank widths. Mirror remains physically off-center.",20,maxw=735,col=MUTED)
    photo(b,PRODUCTS["Mist Grey"],(1700,345,624,320))
    txt(d,1700,700,"MILEstone Urban Living / Elm Metra",23,True)
    txt(d,1700,748,"Mist Grey 24 x 48 Matte / 8 mm",22)
    txt(d,1700,786,"Current SKU 1104435",23,True)
    txt(d,1700,825,"Historic 1102470 crosswalk HOLD",20,col=MUTED)
    txt(d,1700,890,"Single unmodified manufacturer source photo; subtle clouding must not become a fabricated full-face atlas.",21,maxw=612)
    txt(d,1700,1090,"LIGHT vs DARK TEST",22,True)
    txt(d,1700,1133,"At fixed light verify vessel silhouette, black-chrome faucet, shelf shadow and real reflection; reject if all become generic grey.",21,maxw=608,col=MUTED)
    b.save(OUT["LP_01"],optimize=True)


def board_lp_02():
    b,d=base(4,"NORTH LOWER POWDER  /  CUT, SOAP, MIRROR","R06-D | bounded above-shelf finish, true solid wall paper holder preserved")
    pbox(d,(50,247,780,1328),"01  TRUE ORIGINAL FIXTURES")
    pbox(d,(800,247,1660,1328),"02  CUT-STOCK / SHARED JOINT")
    pbox(d,(1682,247,2350,1328),"03  PHYSICAL SECTION HOLD")
    photo(b,SOURCES["holder"][0],(80,350,667,375))
    txt(d,80,750,"Corrected paper holder remains on the original untiled solid wall.",21,True,maxw=640)
    photo(b,SOURCES["powder"][0],(80,849,667,324))
    txt(d,82,1198,"No new soap cavity, second basin, black-chrome accessory or mirror movement.",20,maxw=660,col=MUTED)
    lower_elev(d,930,355,0.326)
    txt(d,839,1223,"Two raw course heights: (2286 - 3.175) / 2 = 1141.4125 mm, before perimeter allowances.",21,maxw=770)
    txt(d,839,1274,"Gross stock spare width: 609.6 - 352.695 - 228.330 = 28.575mm, before kerfs/trims.",20,maxw=765,col=MUTED)
    d.rectangle((1742,399,1781,721),fill=GREY,outline=INK,width=2)
    d.line((1782,390,1782,735),fill=METAL,width=7)
    d.rectangle((1703,452,1805,497),fill="#eae7e2",outline="#808785",width=3)
    txt(d,1823,401,"Original finish face F",22,True)
    txt(d,1823,445,"Mirror / tile / soap mount",21,maxw=420)
    txt(d,1823,483,"~0.002mm modeled offset",21,True)
    txt(d,1730,779,"8mm flat tile is not an overlay solution.",21,True,maxw=592)
    txt(d,1730,849,"Verify real anchor/bearing of existing ~31x32mm soap-mount envelope with physical tile, adhesive, shelf and mirror. No unapproved substrate removal.",21,maxw=579,col=MUTED)
    txt(d,1730,1066,"Mirrored 18in width fixed; proposed ~3mm soft perimeter is a study, NOT field grout or accepted installation detail.",21,maxw=579)
    txt(d,1730,1234,"Top of tiled host sampled near mirror top; actual finish cut remains unverified.",19,maxw=580,col=MUTED)
    b.save(OUT["LP_02"],optimize=True)


def main():
    for k,(p,expected) in SOURCES.items():
        assert p.is_file() and h(p)==expected, f"Missing/mismatched original r01 image {k}"
    for p in PRODUCTS.values():
        assert p.is_file()
    board_n4_01();board_n4_02();board_lp_01();board_lp_02()
    receipt={
        "scope":"R06 design concept boards only; no original scene or image edits",
        "sourceNorthModelSHA256":"76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d",
        "sourcePhotos":{k:{"name":p.name,"sha256":h(p),"dimensions":Image.open(p).size} for k,(p,_) in SOURCES.items()},
        "sourceFactoryImages":{k:{"name":p.name,"sha256":h(p),"dimensions":Image.open(p).size} for k,p in PRODUCTS.items()},
        "newBoardFiles":{k:{"file":p.name,"sha256":h(p),"dimensions":Image.open(p).size,"bytes":p.stat().st_size} for k,p in OUT.items()},
        "status":"UNSCORED R06 / conditional drawing / no authentic full multi-face source or approved physical assembly",
    }
    (HERE/"R06_BOARD_SOURCE_RECEIPT.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    for k,entry in receipt["newBoardFiles"].items():
        print(k,entry["file"],entry["bytes"],entry["sha256"])

if __name__=="__main__":
    main()
