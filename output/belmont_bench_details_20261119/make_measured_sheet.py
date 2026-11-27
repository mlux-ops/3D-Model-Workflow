from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color,black,HexColor
from pathlib import Path
import fitz
p=Path(r'E:\Claude\3D-Model-Workflow\output\belmont_bench_details_20261119'); out=p/'Belmont_Shower_Bench_Measured_Draft_BD01.pdf';c=canvas.Canvas(str(out),pagesize=(2592,1728));W,H=2592,1728
c.setLineWidth(.5);c.rect(90,75,2400,1570); c.line(2310,75,2310,1645)
c.setFont('Helvetica-Bold',23);c.drawString(2330,220,'SHB STUDIO');c.setFont('Helvetica',12)
for i,t in enumerate(['651 W BELMONT','PROJECT 25-012','19 NOV 2026','DESIGN REVIEW','NOT FOR CONSTRUCTION']):c.drawString(2330,190-i*18,t)
c.setFont('Helvetica-Bold',37);c.drawString(2330,89,'BD0.1')
c.saveState();c.translate(2405,470);c.rotate(90);c.setFont('Helvetica',25);c.drawString(0,0,'PENTHOUSE PRIMARY - SHOWER BENCH / MEASURED BASIS');c.restoreState()
def txt(x,y,t,s=15):c.setFillColor(black);c.setFont('Helvetica',s);c.drawString(x,y,t)
def title(x,y,n,t):c.setLineWidth(.6);c.circle(x,y,12);txt(x-4,y-5,str(n),13);txt(x+23,y-2,t,18);c.line(x+23,y-9,x+650,y-9);txt(x+23,y-28,'3" = 1\'-0"   |   MODEL GEOMETRY, NOT FRAMING',11)
def dim(x1,y1,x2,y2,label,off=30):
 c.setLineWidth(.4);c.setStrokeColor(black)
 if y1==y2:
  yy=y1+off;c.line(x1,y1,x1,yy+8);c.line(x2,y2,x2,yy+8);c.line(x1,yy,x2,yy);c.line(x1-5,yy-5,x1+5,yy+5);c.line(x2-5,yy-5,x2+5,yy+5);c.setFont('Helvetica',13);c.drawCentredString((x1+x2)/2,yy+7,label)
 else:
  xx=x1+off;c.line(x1,y1,xx+8,y1);c.line(x2,y2,xx+8,y2);c.line(xx,y1,xx,y2);c.saveState();c.translate(xx-7,(y1+y2)/2);c.rotate(90);c.setFont('Helvetica',13);c.drawCentredString(0,0,label);c.restoreState()
S=18;L=53.358060375;D=17.052193257;h=24.5;pl=52.00026834;pd=15.638130757
# Plan
x,y=180,1120;c.setLineWidth(2);c.rect(x,y,L*S,D*S);c.setDash(9,5);c.setLineWidth(.8);c.rect(x+0.650760784519*S,y+(D-pd)*S/2,pl*S,pd*S);c.setDash();dim(x,y+D*S,x+L*S,y+D*S,'53.358" MODEL / 53 1/2" PROPOSED',38);dim(x,y,x,y+D*S,'17.052" MODEL / 17" PROPOSED',-42)
c.setStrokeColor(HexColor('#999999'));c.setLineWidth(.6);c.line(x-40,y+D*S+.819832*S,x+L*S+40,y+D*S+.819832*S);c.setStrokeColor(black);txt(x,y-43,'REAR FINISH GAP: 0.820" TO MODELED TERRAZZO SKIN. HOLD FOR ACCESS DETAIL.',12);title(x,y-85,1,'FINISH PLAN / RECESSED PLINTH DASHED')
# Elevation
x,y=180,460;c.setLineWidth(2);c.rect(x+0.650760784519*S,y,pl*S,8*S);c.rect(x,y+8*S,L*S,16.5*S);c.setLineWidth(.4);c.line(x-45,y+.5*S,x+L*S+45,y+.5*S);dim(x,y+h*S,x+L*S,y+h*S,'53.358"',30);dim(x,y,x,y+h*S,'24 1/2" FROM MODEL BASE',-45);dim(x+L*S,y+8*S,x+L*S,y+h*S,'16 1/2" BODY',30);txt(x,y-36,'NEARBY FLOOR TOP +1/2" ABOVE BASE; SEAT IS NOMINALLY 24" ABOVE THIS FLOOR.',12);title(x,y-78,2,'FRONT ELEVATION / NO SEAT SLOPE MODELED')
# Side
x,y=1450,1040;c.setLineWidth(2);c.rect(x+(D-pd)*S/2,y,pd*S,8*S);c.rect(x,y+8*S,D*S,16.5*S);dim(x,y+h*S,x+D*S,y+h*S,'17.052"',30);dim(x,y,x,y+8*S,'8" PLINTH',-45);txt(x,y-36,'PLINTH DEPTH: 15.638"; SIDE RECESS ABOUT 0.707".',12);title(x,y-78,3,'SIDE ELEVATION / OPPOSITE SIDE SIMILAR')
# notes below right
x=1390; yy=850
for t in ['CONSTRUCTION DEVELOPMENT HOLDS','1. Model is a solid design mass, not a wood framing assembly.','2. Seat height is unusually tall. Confirm before framing.','3. Establish local shower floor datum, slope and drain direction.','4. Resolve rear gap, preassembly and waterproofing access.','5. Confirm selected terrazzo, cap edges and approved wet/steam use.','6. Engineer frame, floor anchorage and subfloor load path for','   two occupants plus finishes; occupant load basis not yet fixed.','7. Durock is backerboard, not structural support or waterproofing.','8. Frame dimensions follow approved finish build-ups, not this mass.','9. No construction capacity is certified by this source drawing.']:
 txt(x,yy,t,15 if yy==850 else 14);yy-=29
# source footer
for j,t in enumerate(['SOURCE: LIVE REVIT SELECTED CASEWORK 38 / INSTANCE 12779630; 19 NOV 2026.','PH PRIMARY LOCATION VERIFIED BY COORDINATES / ADJACENT PH404 FINISH ELEMENTS.','CASEWORK ALSO CONTAINS NICHE SHELVES; OVERALL ELEMENT BOUNDING BOX IS NOT THE BENCH.','DIMENSIONS SHOWN ARE NATIVE MEASUREMENTS. ROUNDED PROPOSALS ARE NOT APPROVED FRAMING DIMENSIONS.']):txt(180,245-j*26,t,13)
c.save();doc=fitz.open(out);doc[0].get_pixmap(matrix=fitz.Matrix(.5,.5)).save(p/'BD01_preview.png');print(out)

