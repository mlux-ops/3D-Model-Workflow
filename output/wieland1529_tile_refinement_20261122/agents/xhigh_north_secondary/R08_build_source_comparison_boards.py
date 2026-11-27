"""Original-photograph decision boards for North Bath 2 R08.

These boards reproduce the original corrected r01 source images in unchanged
proportion and place prior design reference samples beside them. They do not
recolor original pixels, model physical construction, or synthesize afters.
All output paths begin R08_ and live beside this script.
"""

from pathlib import Path
import hashlib
import json

from PIL import Image, ImageDraw, ImageFont, ImageOps


HERE = Path(__file__).resolve().parent
TASK = HERE.parents[1]
REPO = TASK.parents[1]
SOURCE = REPO / "output" / "wieland_bathroom_continuation_20261122" / "native" / "delivery" / "review"
EVID = TASK / "agents" / "north_secondary" / "evidence"
SOUTH_EVID = TASK / "agents" / "south_bath4" / "evidence"
SHOWER = SOURCE / "renders" / "North" / "North-Bath-2-shower.jpg"
VANITY = SOURCE / "renders-r02" / "North" / "North-Bath-2-vanity.jpg"
CHARCOAL = SOUTH_EVID / "charcoal_swatch.jpg"
CHALK = EVID / "elm_cozy_chalk_review.jpg"
CHELSEA = HERE / "R07_CHELSEA_GRAY_BM_OFFICIAL_REFERENCE.jpg"
EXPECTED = {
    str(SHOWER): "397c12c39d5e576e2d44e1ae9efbf7e70964ed8e2ec24982b8e00a38c191d5c3",
    str(VANITY): "56bcd6be4324a90da21c07d5863b4fbbe78bd0a26e66b8cad515e77539e666de",
    str(CHARCOAL): "295491c2f2af11e26b0b8c54e6484c82a82b96c08f048dbc4ef2261bbf79cc80",
    str(CHALK): "a15fdfd5cc8cc6c0fcaf01cbafa0c386a50108f8dcdc9e2520a96e6732e6cf47",
    str(CHELSEA): "28ab5c54645fc8a399febeb459b57fdd8146352b7683af25ad4dd7e4f9a5cef5",
}

W, H = 2700, 1800
BG = "#F8F7F4"
CARD = "#FFFFFF"
INK = "#283531"
SOFT = "#68746F"
LINE = "#CBD1CA"
GREEN = "#456E67"
ORANGE = "#AB5C40"
YELLOW = "#D8A25E"
CHARCOAL_COLOR = "#494E4A" # diagram only, NOT a calibrated factory color
CHALK_COLOR = "#E8E3D8" # diagram only, NOT a tile-face image
CHELSEA_COLOR = "#7A786E" # diagram only, NOT a BM chip
COPPER_COLOR = "#B77755" # source visual impression, NOT a purchased product


def sha(path: Path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for part in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(part)
    return h.hexdigest()


def font(size, bold=False):
    names = [
        "C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"
    ] if bold else [
        "C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"
    ]
    for name in names:
        if Path(name).is_file():
            return ImageFont.truetype(name, size)
    return ImageFont.load_default(size=size)


def text_block(draw, text, x, y, max_width, size=23, *,
               bold=False, color=INK, max_lines=None, step=None):
    f = font(size, bold)
    lines = []
    for paragraph in text.split("\n"):
        words = paragraph.split()
        if not words:
            lines.append("")
            continue
        line = ""
        for word in words:
            candidate = (line + " " + word).strip()
            if line and draw.textlength(candidate, font=f) > max_width:
                lines.append(line)
                line = word
            else:
                line = candidate
        if line:
            lines.append(line)
    if max_lines is not None and len(lines) > max_lines:
        raise ValueError("Text would overflow (%d lines): %s" % (len(lines), text[:85]))
    advance = step or int(size * 1.39)
    for line in lines:
        draw.text((x, y), line, font=f, fill=color)
        y += advance
    return y


def image_contain(canvas, path: Path, x, y, width, height):
    with Image.open(path) as source:
        img = ImageOps.contain(source.convert("RGB"), (width, height), Image.Resampling.LANCZOS)
        canvas.paste(img, (x+(width-img.width)//2, y+(height-img.height)//2))


def rect(draw, coords, fill, *, line=None, radius=14, stroke=2):
    draw.rounded_rectangle(coords, radius=radius, fill=fill, outline=line, width=stroke)


def rule(draw, y, left=68, right=2635):
    draw.line((left, y, right, y), fill=LINE, width=3)


def new_board(title, subtitle):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 13), fill=GREEN)
    text_block(d, "1529 N WIELAND  /  NORTH BATH 2  /  R08", 72, 39, 1050, 27, bold=True, color=GREEN)
    text_block(d, title, 72, 85, 2080, 53, bold=True)
    text_block(d, subtitle, 74, 158, 2340, 23, color=SOFT)
    text_block(d, "ORIGINAL SOURCE PHOTOS", 2200, 50, 400, 21, bold=True, color=ORANGE)
    text_block(d, "No simulated after", 2200, 83, 400, 21, color=ORANGE)
    rule(d, 207)
    return im, d


def card_header(d, x, y, width, code, title, decision):
    rect(d, (x, y, x+width, y+635), CARD, line=LINE)
    d.rectangle((x+2, y+2, x+width-2, y+11), fill=GREEN)
    text_block(d, code, x+25, y+27, 120, 22, color=GREEN, bold=True)
    text_block(d, title, x+25, y+66, width-60, 30, bold=True)
    text_block(d, decision, x+25, y+114, width-60, 22, bold=True,
               color=ORANGE if "REVISE" in decision or "HOLD" in decision else SOFT)


def chips(d, items, x, y, widths, swatch_paths=None):
    xx=x
    for idx, (fill, label) in enumerate(items):
        rect(d, (xx, y, xx+widths[idx], y+80), fill, radius=7)
        fg = "#FFFFFF" if fill in (CHARCOAL_COLOR, COPPER_COLOR, CHELSEA_COLOR) else INK
        text_block(d, label, xx+13, y+24, widths[idx]-26, 20, bold=True, color=fg, max_lines=1)
        xx += widths[idx]+10


def source_cell(canvas, d, x, y, w, path, title, footnote):
    rect(d, (x, y, x+w, y+92), "#F4F5F1", line=LINE, radius=7)
    image_contain(canvas, path, x+7, y+5, 145, 81)
    text_block(d, title, x+160, y+12, w-173, 18, bold=True, color=INK, max_lines=2)
    text_block(d, footnote, x+160, y+54, w-173, 16, color=SOFT, max_lines=2)


def board_one():
    im, d = new_board(
        "Original / R06 / R07 — fixed-room comparison",
        "Only the original wet and dry renders are visual facts. R06 and R07 are specifications and source-reference boards; neither has an after render."
    )
    text_block(d, "EXISTING WET R01 CAMERA", 72, 231, 820, 25, bold=True, color=GREEN)
    text_block(d, "EXISTING DRY VANITY R01 CAMERA", 1023, 231, 810, 25, bold=True, color=GREEN)
    image_contain(im, SHOWER, 72, 278, 850, 632)
    image_contain(im, VANITY, 1023, 278, 850, 632)
    text_block(d, "Actual orange field / real recessed niche / original chrome on pale controls wall", 74, 931, 857, 20, color=SOFT, max_lines=2)
    text_block(d, "White compact vanity and basin against original near-white backing; Clay floor at base", 1025, 931, 830, 20, color=SOFT, max_lines=2)

    rect(d, (1910, 244, 2632, 975), CARD, line=LINE)
    text_block(d, "WHAT THE TWO VIEWS PROVE", 1942, 281, 654, 26, bold=True, color=GREEN)
    text_block(d, "Wet image", 1942, 342, 650, 23, bold=True)
    text_block(d, "Long actual recessed niche remains legible in source; chrome and white controls wall stay bright. The intense orange original tile carries most visual weight.", 1942, 381, 648, 22, max_lines=5)
    text_block(d, "Vanity image", 1942, 565, 650, 23, bold=True)
    text_block(d, "White-on-white backing offers weak object separation. It cannot show the entire wet/dry junction or opposite low return.", 1942, 604, 648, 22, max_lines=4)
    text_block(d, "Cameras cannot prove R06 / R07 afters or a construction section.", 1942, 815, 652, 22, bold=True, color=ORANGE, max_lines=3)

    rule(d, 1002)
    x1, x2, x3, cw, yy = 70, 955, 1840, 810, 1038
    card_header(d,x1,yy,cw,"r01", "Original saved source", "Baseline: no independent numeric score")
    chips(d, [(COPPER_COLOR,"Orange CGI field"),(CHALK_COLOR,"Pale real niche")],x1+26,yy+177,[340,390])
    text_block(d, "Hierarchy",x1+25,yy+299,740,22,bold=True,color=GREEN)
    text_block(d, "Strong colored back; long band already appears as a physical recess. Dry vanity and wet controls are one pale shared face.",x1+25,yy+332,740,22,max_lines=4)
    text_block(d, "Unresolved",x1+25,yy+473,740,22,bold=True,color=ORANGE)
    text_block(d, "The original CGI is not a verified wet construction or an approved manufacturer selection.",x1+25,yy+509,740,20,max_lines=3)

    card_header(d,x2,yy,cw,"R06-C", "Charcoal / Chalk gallery", "G2 7.425 REVISE  |  whole original face STOP")
    source_cell(im,d,x2+26,yy+177,355,CHARCOAL,"Cortar Charcoal","Square swatch only")
    source_cell(im,d,x2+391,yy+177,375,CHALK,"Cozy Chalk","Single face photo")
    text_block(d, "Hierarchy",x2+25,yy+299,740,22,bold=True,color=GREEN)
    text_block(d, "Dark tile continues on shared wet-controls and dry-vanity wall; pale back/niche/cap. Potential white-object contrast, narrow shaft risk.",x2+25,yy+332,740,22,max_lines=4)
    text_block(d, "Unresolved",x2+25,yy+473,740,22,bold=True,color=ORANGE)
    text_block(d, "Both host triangles cross the room; 9mm tile + setting bed around locked fixtures and genuine face variation unverified.",x2+25,yy+509,740,20,max_lines=4)

    card_header(d,x3,yy,cw,"R07-D", "Chalk wet / Chelsea dry", "G2 7.175 REVISE  |  wet/dry edge HOLD")
    source_cell(im,d,x3+26,yy+177,355,CHALK,"Cozy Chalk","Single face photo")
    source_cell(im,d,x3+391,yy+177,375,CHELSEA,"Chelsea Gray","Styled BM room")
    text_block(d, "Hierarchy",x3+25,yy+299,740,22,bold=True,color=GREEN)
    text_block(d, "Light bathing enclosure and dark dry paint intended to restore vanity contrast without a fully dark shaft.",x3+25,yy+332,740,22,max_lines=4)
    text_block(d, "Unresolved",x3+25,yy+473,740,22,bold=True,color=ORANGE)
    text_block(d, "Y21.577 dry/wet stop has no actual shared-wall corner or verified splash boundary; same host polygon STOP.",x3+25,yy+509,740,20,max_lines=4)
    text_block(d,"Original card uses editorial legend colors; R06/R07 supplier photos are genuine references, NOT full selected-size face packs or a calibrated BM color chip.",85,1721,2470,20,color=SOFT)
    out=HERE/"R08_N2_BOARD_01_ORIGINAL_R06_R07_COMPARISON.png"
    im.save(out,optimize=True)
    return out


def board_two():
    im,d=new_board(
        "Geometry first — why finish remains held",
        "One conditional future route uses the existing recessed back corner; it does not assign new tile to the shared controls/vanity wall."
    )
    text_block(d,"SOURCE WET — UNCHANGED",70,236,730,24,bold=True,color=GREEN)
    image_contain(im,SHOWER,70,278,750,537)
    text_block(d,"SOURCE DRY — UNCHANGED",70,851,730,24,bold=True,color=GREEN)
    image_contain(im,VANITY,70,895,750,537)
    text_block(d,"The two fixed cameras do not show the wet/dry seam and opposite return in one frame.",73,1450,760,20,color=SOFT,max_lines=3)
    d.line((858,240,858,1690),fill=LINE,width=3)

    left=900
    text_block(d,"A / CONTINUOUS HOST CANNOT BE RECOLORED BY WHOLE TRIANGLES",left,246,1660,26,bold=True,color=INK)
    text_block(d,"IFC12459687 faces 0/1: X-12.293704987, normal -X. Each original face crosses BOTH room Y and upper Z limits.",left,290,1630,21,color=SOFT,max_lines=2)
    x0=945
    y0=364
    fullwidth=1600
    scale=fullwidth/(22.450233459-20.067396164)
    def yypos(y): return x0+int((y-20.067396164)*scale)
    room0=yypos(20.188000)
    boundary=yypos(21.577108383)
    back=yypos(22.421659470)
    rect(d,(x0,y0,x0+fullwidth,y0+108),CARD,line=LINE,radius=7)
    d.rectangle((x0+2,y0+3,room0,y0+105),fill="#E2B1A2")
    d.rectangle((room0,y0+3,back,y0+105),fill="#E6E5DC")
    d.rectangle((back,y0+3,x0+fullwidth-2,y0+105),fill="#E2B1A2")
    d.line((boundary,y0-26,boundary,y0+135),fill=ORANGE,width=4)
    text_block(d,"SOURCE OVERHANG",x0,y0+129,300,17,color=ORANGE,bold=True,max_lines=1)
    text_block(d,"R07 proposed Y21.577",boundary-222,y0-58,470,20,bold=True,color=ORANGE,max_lines=1)
    text_block(d,"Bath2 planning Y20.188 to Y22.421659 (not surveyed)",room0+55,y0+55,1200,21,bold=True,color=INK,max_lines=1)
    text_block(d,"BACK OVERHANG",back-50,y0+129,280,17,color=ORANGE,bold=True,max_lines=1)
    text_block(d,"Original triangles also extend to Z8.5344, ~431.4mm above the provisional Z8.103 ceiling.",left+12,y0+177,1600,21,color=SOFT,max_lines=2)

    d.line((900,650,2620,650),fill=LINE,width=3)
    text_block(d,"B / REAL RECESS DATUM DOES NOT SOLVE Ecostat SUPPORT OR NICHE FALL",left,681,1710,26,bold=True)
    # Cross-section schematic only, not a physical assembly.
    rect(d,(965,786,1480,900),CHALK_COLOR,line=LINE,radius=5)
    rect(d,(1120,830,1300,922),CARD,line=GREEN,radius=4)
    text_block(d,"FRONT Y22.421659",969,913,330,19,color=SOFT)
    text_block(d,"REAR Y22.510559",1260,913,300,19,color=SOFT)
    text_block(d,"88.900mm source depth",1076,959,470,21,bold=True,color=GREEN)
    text_block(d,"Niche 457.200mm high",1076,998,480,21,color=INK)
    # cap 
    rect(d,(1675,818,1900,982),CHALK_COLOR,line=LINE,radius=3)
    d.line((1660,818,1916,818),fill=INK,width=5)
    d.rectangle((1770,748,1804,904),fill="#D0D1CF",outline=INK,width=3)
    text_block(d,"Real low wall cap = niche sill",1960,805,620,21,bold=True,color=INK)
    text_block(d,"Z6.502399921m",1960,842,520,25,bold=True,color=GREEN)
    text_block(d,"Ecostat +74.799538mm ABOVE CAP",1960,899,590,21,bold=True,color=ORANGE,max_lines=2)
    text_block(d,"Original sill: horizontal, no fall",1960,967,560,20,color=ORANGE,max_lines=2)
    text_block(d,"No built edge, new support or slope is drawn.",1960,1017,560,19,color=SOFT,max_lines=2)

    d.line((900,1103,2620,1103),fill=LINE,width=3)
    text_block(d,"C / SINGLE CONDITIONAL ARCHITECTURE — NOT A NEW SELECTED FINISH",left,1128,1720,26,bold=True)
    rect(d,(930,1198,2590,1440),CARD,line=LINE)
    d.rectangle((965,1246,1170,1381),fill=CHALK_COLOR,outline=GREEN,width=3)
    text_block(d,"BACK +",984,1285,164,20,bold=True,color=INK)
    text_block(d,"NICHE",984,1320,164,20,bold=True,color=INK)
    text_block(d,"Existing rear 90-degree corner could contain one single, approved wet mineral field.",1200,1234,1280,23,bold=True,color=GREEN,max_lines=2)
    text_block(d,"KEEP original White Dove controls + vanity host, existing low wall/cap, tub, chrome and Clay level floor. No Y21.577 seam.",1200,1303,1250,22,color=INK,max_lines=3)
    d.rectangle((930,1472,2590,1647),fill="#F5EDE5",outline="#CF9A83",width=2)
    text_block(d,"WHY THE FINISH IS HELD",963,1494,960,25,bold=True,color=ORANGE)
    text_block(d,"(1) Original wet-controls paint/waterproof system unverified.  (2) Ecostat backing above cap unverified.  (3) Niche sill has no fall.  (4) Tub family conflicts with schedule.  (5) White vanity remains white-on-white; luxury improvement is unproved.",963,1539,1560,20,color=INK,max_lines=4)
    text_block(d,"No source material, fixture, geometry, wet boundary, finish assembly, cost or photo has been modified.",75,1737,2400,20,color=SOFT)
    out=HERE/"R08_N2_BOARD_02_CONSTRAINT_DECISION.png"
    im.save(out,optimize=True)
    return out


def main():
    for path,expected in EXPECTED.items():
        file=Path(path)
        if not file.is_file():
            raise FileNotFoundError(file)
        found=sha(file)
        if found != expected:
            raise RuntimeError("Immutable source hash mismatch for " + str(file))
    files=[board_one(),board_two()]
    data={
        "version":"North Bath 2 R08 decision",
        "status":"HOLD; no selected R08 finish, no Blender or native after render",
        "original_blend_sha256":"76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d",
        "original_source_checksums":EXPECTED,
        "R06_independent_G2":7.425,
        "R07_independent_G2":7.175,
        "original_independent_G2":None,
        "R08_self_score":None,
        "boards":[{"name":p.name,"sha256":sha(p),"dimensions":[W,H],"candidate_render":False} for p in files],
        "verified_finish_boundary":False,
        "verified_Ecostat_backing":False,
        "verified_niche_sill_slope":False,
        "native_room_only_mask_approved":False,
        "selected_size_Charcoal_or_Chalk_face_set_verified":False,
        "owner_finish_approved":False,
        "image_processing":"Proportional display of exact untouched original CGI source images; schematic geometry and legend colors drawn separately, not applied to photographs"
    }
    (HERE/"R08_N2_SOURCE_AND_BOARD_RECEIPT.json").write_text(json.dumps(data,indent=2)+"\n",encoding="utf8")
    print(json.dumps({"verified_sources":len(EXPECTED),"output_boards":data["boards"]},indent=2))


if __name__=="__main__":
    main()
