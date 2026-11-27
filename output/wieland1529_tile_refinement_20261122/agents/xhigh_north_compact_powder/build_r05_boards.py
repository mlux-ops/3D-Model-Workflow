"""Build two source-faithful R05 diagrams; edits only this role's output."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[2]
SOURCE = ROOT / "wieland_bathroom_continuation_20261122/native/delivery/review/renders/North"
ASSET = BASE / "r05_sources"
OUT1 = BASE / "R05_BOARD_01_ROOM_AND_ELEVATION.png"
OUT2 = BASE / "R05_BOARD_02_REFLECTION_AND_EDGE.png"

INK = "#292d2c"
MUTED = "#626964"
ACCENT = "#856f58"
LINE = "#c8c6bf"
PAPER = "#f5f3ef"
SAND = "#c8bdb0"
GREIGE = "#d3c8ba"
STONE = "#d7d1c7"
DARK = "#4b4542"
WHITE = "#ffffff"

def font(size, bold=False):
    family = "arialbd.ttf" if bold else "arial.ttf"
    candidates = [Path("C:/Windows/Fonts") / family, Path("/usr/share/fonts/truetype/dejavu") / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()

F = {s: font(s) for s in [19, 22, 25, 27, 30, 35, 40, 46, 53]}
FB = {s: font(s, True) for s in [20, 23, 27, 32, 37, 44, 56]}

def text(draw, x, y, msg, size=25, color=INK, bold=False, width=None, leading=1.33):
    ft = FB.get(size, font(size, True)) if bold else F.get(size, font(size))
    lines = []
    for para in msg.split("\n"):
        if width is None:
            lines.append(para)
            continue
        words = para.split(" ")
        cur = ""
        for word in words:
            test = word if not cur else cur+" "+word
            if draw.textbbox((0, 0), test, font=ft)[2] <= width:
                cur = test
            else:
                if cur: lines.append(cur)
                cur = word
        lines.append(cur)
    for line in lines:
        draw.text((int(x), int(y)), line, fill=color, font=ft)
        y += size * leading
    return y

def image_panel(board, path, rect, label, mode="cover"):
    x, y, w, h = rect
    im = Image.open(path).convert("RGB")
    if mode == "cover":
        im = ImageOps.fit(im, (w, h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
    else:
        im.thumbnail((w, h), Image.Resampling.LANCZOS)
    board.paste(im, (x + (w-im.width)//2, y + (h-im.height)//2))
    d = ImageDraw.Draw(board)
    d.rectangle((x,y,x+w,y+h), outline=LINE, width=2)
    text(d,x,y+h+11,label,19,MUTED,width=w)

def canvas(index, subtitle):
    board = Image.new("RGB", (2200,1550), PAPER)
    d = ImageDraw.Draw(board)
    d.rectangle((0,0,2200,15), fill=ACCENT)
    text(d,80,55,"1529 N WIELAND  /  NORTH MAIN POWDER",23,MUTED,True)
    text(d,80,105,subtitle,53,INK,True)
    text(d,80,178,"R05 | ONE DISTINCT LIGHT-MINERAL CHALLENGER | CONCEPT / REVISE",22,ACCENT,True)
    d.line((80,227,2120,227),fill=LINE,width=3)
    d.line((80,1454,2120,1454),fill=LINE,width=2)
    text(d,80,1470,"SOURCE: ORIGINAL SAVED r01 RENDER + MANUFACTURER PHOTOGRAPHS | NOT AN AFTER RENDER",19,MUTED)
    text(d,1900,1470,f"{index:02d}  /  02",23,INK,True)
    return board

def elevation(d, ox, top, scale=0.388, extent="all"):
    # Width = 1139.825 mm; 31-in shelf; mirror from 31 to 111 in above native floor.
    wall_w = 1139.825 * scale
    wall_h = 2819.4 * scale
    fl = 330.105 * scale
    mir = 457.2 * scale
    fr = 352.520 * scale
    shelf_y = top + 2032.0*scale
    bottom = top + wall_h
    x1, x2 = ox, ox + wall_w
    d.rectangle((x1,top,x2,bottom), fill=SAND, outline="#978e85",width=3)
    # Continuous stack-bond study / horizontal lines on both exposed flanks,
    # nominal 32-in = 812.8 mm, actual work size and perimeter held.
    for yy_mm in (812.8, 1625.6):
        yy = shelf_y - (yy_mm*scale)
        d.line((x1+3,yy,x1+fl-4,yy),fill="#a49c90",width=2)
        d.line((x1+fl+mir+4,yy,x2-3,yy),fill="#a49c90",width=2)
    # Existing mirror reads as reflection, not a second installation.
    mx = ox+fl
    d.rectangle((mx,top,mx+mir,shelf_y),fill="#d8dcd9",outline="#747c79",width=3)
    # Mirror has ambient reflection in muted tonal gesture, not a fabricated second basin.
    d.rectangle((mx+10,top+9,mx+mir-9,shelf_y-9), fill="#d3d5d2")
    ry = shelf_y-140
    d.rounded_rectangle((mx+mir*.23, ry, mx+mir*.77,ry+60),radius=15,fill="#5b5755",outline="#f2eee6",width=3)
    d.line((mx+mir*.25,ry+17,mx+mir*.7,ry+25),fill="#d9d3c9",width=4)
    d.rectangle((mx+mir*.42,ry-95,mx+mir*.57,ry-31),fill="#b3aaa3")
    text(d,mx+mir*.08,top+26,"MIRROR",19,"#616b66",True)
    text(d,mx+mir*.09,top+57,"REFLECTION",19,"#616b66")
    # Original shelf uninterrupted, true visible edge and body shadow; diagram only.
    d.rectangle((x1-10,shelf_y,x2+10,shelf_y+17),fill=STONE,outline="#908a81",width=2)
    d.rectangle((x1-10,shelf_y+17,x2+10,shelf_y+25),fill="#a9a49b")
    # Original actual single vessel on shelf.
    d.rounded_rectangle((ox+wall_w/2-102,shelf_y-54,ox+wall_w/2+102,shelf_y+5),radius=14,fill=DARK,outline="#eeeae5",width=3)
    d.line((ox+wall_w/2-83,shelf_y-27,ox+wall_w/2+80,shelf_y-22),fill="#d8d4ca",width=6)
    # Same retained metal faucet: profile placeholder, not second fixture.
    cx = ox+wall_w/2
    d.rounded_rectangle((cx-9,shelf_y-110,cx+9,shelf_y-48),radius=5,fill="#ac8654")
    d.polygon([(cx-3,shelf_y-100),(cx+30,shelf_y-100),(cx+38,shelf_y-85),(cx+28,shelf_y-79),(cx-3,shelf_y-90)],fill="#b69262")
    d.line((x1,top,x2,top),fill="#665d55",width=3)
    # Width dimensions across top
    yy=top-47
    for bx in (x1,x1+fl,x1+fl+mir,x2):
        d.line((bx,yy-6,bx,top),fill="#6f756e",width=2)
    for start,end,label in [(x1,x1+fl,"330.105"),(x1+fl,x1+fl+mir,"457.200"),(x1+fl+mir,x2,"352.520")]:
        d.line((start,yy,end,yy),fill="#6f756e",width=2)
        width=d.textbbox((0,0),label,font=F[19])[2]
        text(d,(start+end-width)/2,yy-27,label,19,MUTED)
    # Vertical datum note
    d.line((x1-47,top,x1-47,shelf_y),fill=MUTED,width=2)
    text(d,x1-58,top+100,"80 in",19,MUTED)
    text(d,x1-60,shelf_y+95,"31 in",19,MUTED)
    d.line((x1-47,shelf_y,x1-47,bottom),fill=MUTED,width=2)
    return {"wall":(x1,top,x2,bottom),"mirror":(mx,top,mx+mir,shelf_y),"shelf":(x1,shelf_y,x2,shelf_y+25)}

def board_one():
    b=canvas(1,"A quieter mineral wall, a stronger stone object")
    d=ImageDraw.Draw(b)
    text(d,87,270,"01  ORIGINAL ROOM EVIDENCE",27,INK,True)
    image_panel(b,SOURCE/"North-Powder-vanity.jpg",(85,322,635,478),"Original r01. Orange/white rows bracket the mirror.")
    text(d,87,860,"READ CORRECTLY",23,ACCENT,True)
    text(d,87,903,"One dark, heavily veined vessel.",24,INK,width=630)
    text(d,87,943,"The vessel and toilet seen farther back are mirror reflections, not additional fixtures.",23,MUTED,width=640)
    text(d,87,1050,"Design problem: two graphic flank bands compete with the original real-and-reflected stone.",23,INK,width=635)
    text(d,790,270,"02  PROPOSED STUDY ELEVATION",27,INK,True)
    el=elevation(d,934,368,0.37)
    text(d,818,1322,"True flank spans / existing mirror and shelf",21,MUTED,width=745)
    text(d,818,1358,"Vertical 16 x 32 Sand, aligned quiet joints",22,INK,True,width=745)
    text(d,1580,270,"03  VERIFIED PRODUCT IMAGE",27,INK,True)
    image_panel(b,ASSET/"sand_manufacturer_16x32_reference.jpg",(1580,322,525,346),"MILEstone Sand 16x32 product source photo.")
    image_panel(b,ASSET/"sand_elm_supplier_reference.jpg",(1580,747,246,324),"Elm Sand source color image.")
    text(d,1851,755,"MILESTONE",23,ACCENT,True)
    text(d,1851,797,"Plaster 2.0",26,INK,True)
    text(d,1851,846,"Sand / Matte",23,INK,width=245)
    text(d,1851,890,"16 x 32 nominal",21,INK,width=245)
    text(d,1851,931,"8 mm body",21,INK,width=245)
    text(d,1851,976,"SKU 1104974",21,ACCENT,True,width=245)
    text(d,1580,1147,"CONCEPT HOLD",22,ACCENT,True)
    text(d,1580,1192,"Current factory and newer Elm: 1104974. Older brochure: 1102914. Written replacement/alias proof and actual lot held.",21,MUTED,width=510)
    text(d,1580,1357,"No manufacturer atlas. No physical mount detail.",19,MUTED,width=510)
    b.save(OUT1,optimize=True)

def board_two():
    b=canvas(2,"Reflections, finishes, and the fixed face")
    d=ImageDraw.Draw(b)
    text(d,85,273,"01  ACTUAL FAUCET / STONE / MIRROR",27,INK,True)
    image_panel(b,SOURCE/"North-Powder-faucet-detail.jpg",(85,325,740,550),"Unchanged r01 detail: one real sink + reflected sink.")
    text(d,88,930,"PRESERVE THE OPTICAL COMPOSITION",24,ACCENT,True)
    text(d,88,976,"Real vessel: front, dark stone with white veins.",23,INK,width=720)
    text(d,88,1018,"Mirror: one reflected image of that vessel and toilet.",23,INK,width=720)
    text(d,88,1085,"The original pale quartzite shelf is the horizontal datum; the apparent depth/shadow at its front is a retained edge, not a new brass reveal.",22,MUTED,width=728)
    text(d,88,1231,"Retain bronze Vivenis deck faucet, nearby soap dish, towel ring, mirror and all light sources.",22,MUTED,width=725)
    text(d,887,273,"02  TARGET TWO-FLANK ELEVATION",27,INK,True)
    el=elevation(d,1020,380,0.338)
    text(d,885,1350,"Mirror + shelf flush to existing wall: construction HOLD",22,ACCENT,True,width=650)
    text(d,1580,273,"03  PRODUCT / DETAIL CONTROL",27,INK,True)
    image_panel(b,ASSET/"sand_manufacturer_16x32_reference.jpg",(1580,323,522,335),"Single Sand product image; not a face set.")
    text(d,1580,728,"A real section must verify",24,INK,True)
    text(d,1580,780,"F = fixed existing mirror-visible face and room-side wall plane (~0.004 mm difference in native model).",21,MUTED,width=520)
    # Section as hypothesis, not an installed detail; draw spaced layers.
    sx,sy=1630,965
    d.line((sx,sy-16,sx,sy+220),fill="#4d5753",width=6)
    d.rectangle((sx+65,sy+1,sx+91,sy+220),fill=GREIGE,outline="#8c857b",width=2)
    d.rectangle((sx+115,sy+1,sx+155,sy+220),fill="#d8d3c9",outline="#adaba3",width=2)
    d.line((sx+92,sy+7,sx+113,sy+7),fill=ACCENT,width=3)
    d.line((sx+92,sy+214,sx+113,sy+214),fill=ACCENT,width=3)
    text(d,sx-10,sy+244,"F",23,INK,True)
    text(d,sx+57,sy+244,"tile",20,INK)
    text(d,sx+115,sy+244,"backing?",19,MUTED)
    text(d,1580,1310,"SECTION SCHEMATIC ONLY",22,ACCENT,True)
    text(d,1580,1347,"8 mm tile + unknown adhesive behind F; never add thickness in front of mirror.",19,MUTED,width=520)
    b.save(OUT2,optimize=True)

if __name__ == "__main__":
    board_one()
    board_two()
    for path in (OUT1,OUT2):
        im=Image.open(path)
        print(path.name, im.size, path.stat().st_size)
