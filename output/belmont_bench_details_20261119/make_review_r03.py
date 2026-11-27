from reportlab.pdfgen import canvas
from reportlab.lib.colors import black,HexColor
from pathlib import Path
import fitz
p=Path(r'E:\Claude\3D-Model-Workflow\output\belmont_bench_details_20261119')
c=canvas.Canvas(str(p/'Review_Assembly_R03.pdf'),pagesize=(2592,1728))
def text(x,y,t,s=17,b=False):
 c.setFillColor(black);c.setFont('Helvetica-Bold' if b else 'Helvetica',s);c.drawString(x,y,t)
def lines(x,y,ls,s=17,dy=28):
 for n,t in enumerate(ls):text(x,y-n*dy,t,s)
def base(num,title):
 c.setStrokeColor(black);c.setLineWidth(.5);c.rect(90,75,2400,1570);c.line(2310,75,2310,1645)
 text(2330,220,'SHB STUDIO',23,True)
 lines(2330,190,['651 W BELMONT','PROJECT 25-012','19 NOV 2026','REVIEW DRAFT R03','NOT FOR CONSTRUCTION'],12,18)
 text(2330,89,num,37,True)
 c.saveState();c.translate(2405,470);c.rotate(90);text(0,0,title,25);c.restoreState()
 text(150,1590,title,27,True);text(150,1550,'PROPOSED CONCEPTS ONLY. 18 IN. FRONT SEAT HEIGHT PROPOSED. MEMBER SIZES, CONNECTIONS AND REAR GAP REMAIN UNRESOLVED.',17)
def title(x,y,n,t):
 c.setLineWidth(.6);c.circle(x,y,12);text(x-4,y-5,str(n),13);text(x+23,y-2,t,19,True);c.line(x+23,y-10,x+920,y-10);text(x+23,y-33,'NTS - DIAGRAMMATIC / DO NOT SCALE OR FABRICATE',12)
def rect(x,y,w,h,lw=1.5):c.setLineWidth(lw);c.rect(x,y,w,h)
def arrow(x,y,xx,yy):
 c.setLineWidth(1.2);c.line(x,y,xx,yy);c.line(xx,yy,xx-7,yy+12);c.line(xx,yy,xx+7,yy+12)
def leader(x,y,xx,yy,t):
 c.setLineWidth(.5);c.line(x,y,xx,yy);c.line(xx,yy,xx+18,yy);text(xx+25,yy-5,t,15)
base('BD0.2','PENTHOUSE PRIMARY / FRAMING & LOAD-PATH REVIEW')
# conceptual plan
x,y=200,1110;rect(x,y,900,260,2.3);rect(x+30,y+30,840,200,.7)
for dx in [30,240,450,660,840]:rect(x+dx,y+30,25,200,1)
c.setDash(7,5);rect(x-20,y-20,940,300,.5);c.setDash()
leader(640,1250,1200,1300,'TRANSVERSE TOP SUPPORTS; SIZE / SPACING BY ENGINEER')
leader(1000,1140,1200,1220,'PERIMETER RAILS OVER VERTICAL SUPPORTS')
leader(1080,1090,1200,1140,'DASHED: FINISH ENVELOPE, NOT CUT LENGTH')
title(200,1030,1,'TOP FRAMING PLAN / CONTINUOUS SOLID DECK ABOVE')
# longitudinal cut
x,y=200,500;rect(x+30,y,840,45);rect(x,y+380,900,40);rect(x,y+420,900,25,.8)
for dx in [30,240,450,660,840]:rect(x+dx,y+45,25,335)
for dx in [120,450,780]:arrow(x+dx,y+530,x+dx,y+455)
c.setLineWidth(.6);c.line(x+30,y+45,x+865,y+380);c.line(x+865,y+45,x+30,y+380)
text(1200,1020,'ARROWS: OCCUPANTS + FINISH DEAD LOAD',16,True)
rect(x-20,y-55,940,35,.8)
for dx in [50,440,830]:arrow(x+dx,y-60,x+dx,y-105)
leader(1110,900,1220,920,'SOLID STRUCTURAL DECK; ALL EDGES SUPPORTED')
leader(1060,750,1220,830,'ALIGNED POSTS / STUDS; NO LONG UNSUPPORTED SPAN')
leader(1000,630,1220,740,'SHEATHING OR BRACING FOR RACKING RESISTANCE')
leader(1000,515,1220,650,'BOTTOM FRAME ANCHORED TO VERIFIED STRUCTURE')
leader(1050,460,1220,560,'FLOOR BLOCKING / JOISTS: SURVEY & ENGINEER')
title(200,330,2,'LONGITUDINAL SECTION / INDEPENDENT OF WALL')
lines(1200,440,['No strength is assigned to terrazzo, mortar, Durock or shower tray.','Do not bear the frame on foam pan, loose mortar or tile alone.','No wall ledger is assumed. Check overturning and lateral loads.','Recessed plinth changes support geometry; detail its load transfer.'],16,27)
lines(200,230,['DESIGN CHECK: Two simultaneous occupants plus complete finish/frame dead load; engineer to establish occupant weights,','concentrated edge loads, dynamic effects, lateral force, stability, allowable deflection and connections. No capacity rating yet.','CUT-LENGTH RULE: Approved finish dimension minus actual finish/backer/deck build-ups. See BD0.0 for proposed height; rear gap remains on HOLD.'],17,29)
c.showPage()
base('BD0.3','PENTHOUSE PRIMARY / WET-ASSEMBLY & INSTALLATION REVIEW')
# side schematic stepped polygon
pts=[(240,780),(240,1190),(770,1170),(770,780),(740,780),(740,560),(270,560),(270,780)]
pa=c.beginPath();pa.moveTo(*pts[0])
for a in pts[1:]:pa.lineTo(*a)
pa.close();c.setLineWidth(2.2);c.drawPath(pa)
# separate wall
rect(125,520,35,760,.6)
c.setLineWidth(.5);c.line(160,1250,240,1250);text(170,1280,'G = HOLD',15,True)
# upper layers + membrane
for offset,lw in [(12,.6),(24,.7),(36,1.3)]:
 c.setLineWidth(lw);c.line(240,1190-offset,770,1170-offset)
c.setStrokeColor(HexColor('#777777'));c.setDash(8,4);c.setLineWidth(2)
c.lines([(245,1154,765,1134),(245,1154,245,785),(245,785,275,785),(275,785,275,565),(275,565,180,565),(765,1134,765,785),(765,785,735,785),(735,785,735,565),(735,565,900,565)])
c.setDash();c.setStrokeColor(black)
text(320,1220,'SLOPE TO FRONT: PROPOSED / VERIFY DRAIN ROUTE',14,True)
leader(650,1185,950,1225,'A  TERRAZZO CAP / TILE; PRODUCT & EDGE DETAIL TBD')
leader(650,1168,950,1170,'B  COMPATIBLE SETTING MORTAR; NO VOIDED SUPPORT')
leader(650,1145,950,1115,'C  BONDED WATER / VAPOR MEMBRANE (DASHED)')
leader(650,1120,950,1060,'D  CEMENT BACKER + STRUCTURAL DECK; THICKNESSES TBD')
leader(700,950,950,1005,'E  DRY WOOD FRAME; ENGINEERED SUPPORT BELOW')
leader(750,780,950,925,'WRAP RECESSED CORNERS / SOFFIT; NO EXPOSED WOOD')
leader(800,565,950,845,'JOIN PAN MEMBRANE; DO NOT LEAVE A REAR DEAD POCKET')
text(340,665,'H = 18 IN. AT FRONT',19,True)
text(950,760,'SEQUENCE REQUIRES MANUFACTURER REVIEW',19,True)
lines(950,720,['1. Verify structure, drain, seat height, finish thickness and clear gap.','2. Install engineered anchorage / blocking before waterproofing.','3. Frame and sheath; establish drainage slope in substrate.','4. Complete rear-facing finish/assembly while it remains accessible.','5. Integrate bench, recess and pan membrane with inspectable laps.','6. Inspect/test assembly before concealing with terrazzo.','7. Install finishes and movement joints; protect through completion.'],16,28)
title(200,420,1,'TRANSVERSE ASSEMBLY / LAYERS EXAGGERATED')
text(1500,1430,'COORDINATION GATES',21,True)
lines(1500,1385,['Rear gap is ~0.820" in model, NOT approved.','A workable gap must permit membrane continuity,','tool access, cleaning and inspection. Do not fill','or widen it without owner/design coordination.','','Steam service classification remains unconfirmed.','Approve the complete system, not a membrane alone.','No improvised second vapor barrier behind Durock.','','Specify terrazzo thickness, moisture/steam use,','edge treatment, full support and movement joints.','Resolve cap overhangs and exposed recess finish.'],16,27)
# source summaries intentionally concise
text(200,330,'MANUFACTURER BASIS / NOT A PROJECT-SPECIFIC APPROVAL',18,True)
lines(200,295,['[S1] Schluter handbook pp.17,19: solid-backed wood benches are listed; steam classification determines the assembly.','Slope horizontal surfaces to drain. Treat joints/penetrations; provide movement joints. Steam inlet sealing differs from other penetrations.','[S2] USG: Durock is water-durable but vapor permeable. Separate waterproof/vapor control is required where specified.','The diagrams above are proposed coordination details, not manufacturer-issued details or engineered framing.'],15,25)
links=[('S1 - Schluter Shower System Installation Handbook','https://assets.schluter.com/asset/570120892212/document_i2tt9fh4sp2n562jmirhppbv4o/shower-system-installation-handbook.pdf'),('S2 - USG Durock Cement Board Systems Catalog','https://www.usg.com/api/download-center/v1/assets/063700dc-c320-57af-8f36-2abbe2665e54?country=us&download=true')]
for i,(label,url) in enumerate(links):
 yy=160-i*25;text(200,yy,label+' [click to open]',13);c.linkURL(url,(200,yy-3,1050,yy+16),relative=0)
c.save()
out=fitz.open();out.insert_pdf(fitz.open(p/'Proposed_Height_R03.pdf'));out.insert_pdf(fitz.open(p/'Belmont_Shower_Bench_Measured_Draft_BD01.pdf'));out.insert_pdf(fitz.open(p/'Review_Assembly_R03.pdf'));out.save(p/'Belmont_Shower_Bench_Review_R03.pdf')
for i in range(4):out[i].get_pixmap(matrix=fitz.Matrix(.5,.5)).save(p/f'R03_page{i+1}.png')
print('3-page R02 review PDF generated')

