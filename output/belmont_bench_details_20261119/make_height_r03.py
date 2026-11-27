from reportlab.pdfgen import canvas
from reportlab.lib.colors import black,HexColor
from pathlib import Path
import fitz
p=Path(r'E:\Claude\3D-Model-Workflow\output\belmont_bench_details_20261119')
c=canvas.Canvas(str(p/'Proposed_Height_R03.pdf'),pagesize=(2592,1728))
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

base('BD0.0','PENTHOUSE PRIMARY / COMFORT HEIGHT REVISION')
text(160,1470,'PROPOSED: 18 IN. FINISHED SEAT HEIGHT AT FRONT EDGE',27,True)
lines(160,1425,['Existing model is nominally 24 in. above nearby finish floor. Lower finished front edge by 6 in., subject to local floor survey.',
'Preserve the independent stepped design, width, depth and plinth. Change seat elevation and introduce drainage slope only.'],18,32)
S=24; x=220;y=640; D=17.052193257; drop=D/48
# side: rear at left; front at right
floor=y;plinth=7.5*S;front=18*S;rear=(18+drop)*S
c.setLineWidth(.5);c.line(x-80,y,x+D*S+80,y)
pts=[(x+17,y),(x+D*S-17,y),(x+D*S-17,y+plinth),(x+D*S,y+plinth),(x+D*S,y+front),(x,y+rear),(x,y+plinth),(x+17,y+plinth)]
pa=c.beginPath();pa.moveTo(*pts[0])
for a in pts[1:]:pa.lineTo(*a)
pa.close();c.setLineWidth(2);c.drawPath(pa)
c.setDash(9,5);c.setLineWidth(.7);c.line(x-35,y+24*S,x+D*S+35,y+24*S);c.setDash()
text(x+20,y+24*S+15,'EXISTING MODEL TOP: +24 IN.',15)
leader(x+D*S,y+front,850,1110,'FRONT FINISHED TOP +18 IN. / LOWER BY 6 IN.')
leader(x,y+rear,850,1045,'REAR TOP +18.355 IN. (ABOUT 18 3/8 IN.)')
leader(x+150,y+rear-4,850,980,'PROPOSED 1/4 IN. PER FOOT FALL TO FRONT')
leader(x+17,y+plinth,850,880,'RETAIN PLINTH TOP: NOMINAL +7 1/2 IN. AFF')
leader(x+100,y,850,770,'DATUM 0: LOCAL FINISHED SHOWER FLOOR AT FRONT')
text(220,590,'SIDE SECTION: 4 IN. = 1 FT AT 100% ON 36 x 24 SHEET',14)
text(220,550,'Slope shown geometrically. Final direction must reach the drain, not trap water behind bench.',15)
text(1450,1250,'FINISH / FRAME SETOUT',21,True)
lines(1450,1205,['18 in. is the FINISHED surface, not framing height.','Set substrate slope before membrane and finish.','','Top-of-frame elevation at front:','  18 in. minus complete top assembly thickness.','Assembly includes terrazzo + setting mortar +','membrane/bond coats + Durock + structural deck.','','Use selected actual thicknesses. No assumed','18 mm terrazzo or nominal mortar allowance.','Rear frame is higher by depth x approved slope.','Maintain consistent finish thickness front to rear.'],17,29)
text(1450,805,'TWO-PERSON GEOMETRY / NOT CAPACITY',21,True)
lines(1450,760,['Retain model width 53.358 in. and depth 17.052 in.','Width allowance is about 26.679 in. per person.','This is space planning, not a load certification.','Engineer for two occupants and finishes, including','edge loading, lateral forces and stability.'],17,29)
text(160,440,'DATUM AND DESIGN INTENT',20,True)
lines(160,400,['Existing floor reference is Revit floor 11559737, top Z 37.708333 ft; local shower slope has not been verified.',
'If that datum is confirmed at the seat front, proposed front top Z = 39.208333 ft (existing top Z = 39.708333 ft).',
'Rear top is 0.355 in. higher across actual 17.052 in. depth. Do not round the drainage fall away.',
'Keep original source sheet BD0.1 as a record only; proposed height on THIS sheet supersedes its height hold.',
'Rear gap and waterproofing/cleaning access remain unresolved. No shared model has been edited.'],17,30)
text(160,210,'HEIGHT REFERENCE',18,True)
text(160,175,'U.S. Access Board guidance uses 17-19 in. shower-seat height. 18 in. is selected as a practical midpoint, not an ADA compliance claim.',15)
u='https://www.access-board.gov/ada/guides/chapter-6-bathing-rooms/'
text(160,140,'Source: Access Board, Bathing Rooms / Shower Seats [click to open]',14)
c.linkURL(u,(160,135,1150,158),relative=0)
c.save()
