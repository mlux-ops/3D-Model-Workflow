from pathlib import Path
from reportlab.pdfgen import canvas
import fitz, math
p=Path(r'E:\Claude\3D-Model-Workflow\output\belmont_bench_details_20261119')
c=canvas.Canvas(str(p/'R05_content.pdf'),pagesize=(2592,1728))
W=53.358060375;D=17.052193257;H=18;P=7.5;drop=D/48
T=.7086614+.125+.5+.75;V=.7086614+.125+.5+.5
FW=W-2*V;FD=D-2*V;PW=52.00026834;PD=15.638130757

def tx(x,y,s,z=16,b=False):c.setFont('Helvetica-Bold' if b else 'Helvetica',z);c.drawString(x,y,s)
def ls(x,y,a,z=16,dy=27):
 for i,s in enumerate(a):tx(x,y-i*dy,s,z)
def line(x,y,X,Y,w=.6):c.setLineWidth(w);c.line(x,y,X,Y)
def rect(x,y,w,h,lw=1.2):c.setLineWidth(lw);c.rect(x,y,w,h)
def path(a,lw=1.8):
 c.setLineWidth(lw);q=c.beginPath();q.moveTo(*a[0])
 for xy in a[1:]:q.lineTo(*xy)
 q.close();c.drawPath(q)
def dim(x,y,X,Y,t,off=28):
 if abs(y-Y)<.01:
  yy=y+off;line(x,y,x,yy+8,.3);line(X,Y,X,yy+8,.3);line(x,yy,X,yy,.4)
  for a in [x,X]:line(a-4,yy-4,a+4,yy+4,1)
  tx((x+X)/2-3.6*len(t),yy+10,t,13)
 else:
  xx=x+off;line(x,y,xx+8,y,.3);line(X,Y,xx+8,Y,.3);line(xx,y,xx,Y,.4)
  for a in [y,Y]:line(xx-4,a-4,xx+4,a+4,1)
  c.saveState();c.translate(xx-10,(y+Y)/2);c.rotate(90);tx(-3.4*len(t),0,t,13);c.restoreState()
def leader(x,y,X,Y,s):line(x,y,X,Y,.4);line(X,Y,X+15,Y,.4);tx(X+20,Y-5,s,15)
def title(x,y,n,s,scale='3 IN. = 1 FT AT 100% / 36 x 24 SHEET'):
 c.circle(x,y,12);tx(x-4,y-5,str(n),13);tx(x+22,y-3,s,18,True);line(x+22,y-12,x+650,y-12);tx(x+22,y-34,scale,11)
def head(s):tx(220,1570,s,25,True);tx(220,1533,'PROPOSED CONSTRUCTION STUDY R05 | NOT FOR CONSTRUCTION | ENGINEER + WATERPROOFING REVIEW REQUIRED',15)
def sect(x,y,label):
 c.setLineWidth(.8);c.circle(x,y,13);tx(x-4,y-4,label,12);line(x,y-13,x,y-34)
def hatch(x,y,w,h):
 rect(x,y,w,h,1.4)
 line(x,y,x+w,y+h,.4);line(x+w,y,x,y+h,.4)
# Sheet 1 finished geometry
head('PENTHOUSE PRIMARY / FINISHED BENCH SETOUT')
s=18;x=255;y=1120
rect(x,y,W*s,D*s,2);c.setDash(6,4);rect(x+.65076*s,y+.707*s,PW*s,PD*s,.5);c.setDash()
dim(x,y+D*s,x+W*s,y+D*s,'53.358 IN. FINISHED - PRESERVE MODEL',40);dim(x+W*s,y,x+W*s,y+D*s,'17.052 IN.',48)
for xx in [x+200,x+650]:line(xx,y+D*s-40,xx,y+40,.7);line(xx,y+40,xx-7,y+50);line(xx,y+40,xx+7,y+50)
tx(x+300,y+140,'FALL TO FRONT 1/4 IN. / FT',15,True)
line(x-10,y+D*s+.820*s,x+W*s+10,y+D*s+.820*s,.6)
sect(x+W*s/2,y-25,'B');title(x,y-80,1,'FINISHED PLAN / DASHED PLINTH BELOW')
ls(1450,1440,['DESIGN SETOUT', 'Finished front seat: 18 in. above local finished floor.', 'Rear top: 18.355 in. with proposed drainage fall.', 'Width/depth retained from native Revit geometry.', 'Rear finish gap: 0.820 in. modeled, NOT approved.', 'Keep bench separate from wall; no wall ledger.', '', 'Field-confirm local floor elevation and rear drainage.', 'Do not round away the 0.355 in. drainage fall.', 'No arbitrary new wall gap or finish envelope chosen.'],17,30)
x=255;y=570
path([(x+.65076*s,y),(x+(W-.707)*s,y),(x+(W-.707)*s,y+P*s),(x+W*s,y+P*s),(x+W*s,y+H*s),(x,y+H*s),(x,y+P*s),(x+.65076*s,y+P*s)])
dim(x,y+H*s,x+W*s,y+H*s,'53.358 IN.',35);dim(x,y,x,y+H*s,'18 IN. FINISHED FRONT',-35)
line(x-25,y,x+W*s+25,y,.4);tx(x+340,y-28,'LOCAL FINISHED FLOOR = 0',13)
dim(x+W*s,y,x+W*s,y+P*s,'7.5 IN.*',45);title(x,y-85,2,'FRONT ELEVATION / STEPPED PLINTH')
x=1530;y=570
path([(x+.707*s,y),(x+(D-.707)*s,y),(x+(D-.707)*s,y+P*s),(x+D*s,y+P*s),(x+D*s,y+H*s),(x,y+(H+drop)*s),(x,y+P*s),(x+.707*s,y+P*s)])
dim(x,y+(H+drop)*s,x+D*s,y+(H+drop)*s,'17.052 IN.',40)
leader(x,y+(H+drop)*s,1940,925,'REAR +18.355 IN.')
leader(x+D*s,y+H*s,1940,850,'FRONT +18 IN.')
leader(x+.707*s,y+P*s,1940,715,'RECESS ~0.707 IN.')
title(x,y-85,3,'SIDE ELEVATION')
ls(255,365,['* Plinth top nominally 7.5 in. above nearby model floor; verify local shower floor datum before cutting.', 'Native source: Casework38 / instance 12779630; bench solid isolated from unrelated niche shelves.', 'Original top was nominally 24 in. AFF. This proposed sheet supersedes that height; no shared model changed.', 'Use full-size dimensions, not scale measurements. Framing dimensions derive from approved actual finish build-ups.'],17,30)
ls(1450,365,['ROUNDING / FIELD CHECK', '53.358 x 17.052 in. retained as source dimensions.', 'Any rounding to 1/2 in. needs design coordination,', 'particularly at narrow rear gap and plinth edges.'],17,30)
c.showPage()
# sheet2 construction framing proposal
head('PENTHOUSE PRIMARY / PROPOSED WOOD FRAMING')
x=255;y=1120;s=18
# actual candidate frame around finish dashed
c.setDash(5,4);rect(x,y,W*s,D*s,.5);c.setDash()
fx=x+V*s;fy=y+V*s
rect(fx,fy,FW*s,FD*s,1.8)
for yy in [fy,fy+(FD-1.5)*s]:rect(fx,yy,FW*s,1.5*s,.8)
# blocking at ~12 maximum equal bays, diagram sized candidate
bay=(FW-1.5)/5
for i in range(6):hatch(fx+i*bay*s,fy+1.5*s,1.5*s,(FD-3)*s)
dim(fx,fy+FD*s,fx+FW*s,fy+FD*s,f'{FW:.3f} IN. FRAME O/S - PROVISIONAL',45)
dim(fx+FW*s,fy,fx+FW*s,fy+FD*s,f'{FD:.3f} IN.*',65)
leader(fx+bay*s+12,fy+100,1450,1320,'F1 - 2x4 TOP RAILS / CROSS MEMBERS, ON EDGE')
ls(1470,1270,['Candidate layout: six cross-member stations.', 'Five equal bays ~9.64 in. center-to-center.', 'No spacing exceeds proposed 12 in. maximum.', 'All sizes/spacing subject to engineer verification.', 'P1: 3/4 in. exterior-glue structural plywood deck.', 'Support all deck edges; no floating butt joints.'],16,29)
c.setDash(10,4);line(x-35,y+D*s/2,x+W*s+35,y+D*s/2,.5);c.setDash();sect(x-35,y+D*s/2,'A');sect(x+W*s+35,y+D*s/2,'A')
title(x,1030,1,'TOP FRAMING PLAN / FINISH ENVELOPE DASHED')
x=255;y=480;s=18
# proposed longitudinal section top rails / posts aligned within plinth
bfw=PW-2*V;bx=x+(.65076+V)*s;top=H-T
rect(bx,y-50,bfw*s,1.5*s,1.7)
rect(x+V*s,y+(top-3.5)*s,FW*s,3.5*s,1.8)
for i in [0,1,2,3,4,5]:
 xx=bx+i*(bfw-1.5)/5*s
 hatch(xx,y-23,1.5*s,(top-3.5)*s+23)
rect(x+V*s,y+top*s,FW*s,.75*s,.8)
c.setDash(4,4);rect(x,y,W*s,H*s,.4);c.setDash()
line(x-15,y,x+W*s+15,y,.4);tx(x+20,y+7,'FINISHED FLOOR DATUM',12)
line(x-15,y-50,x+W*s+15,y-50,.8);tx(x+20,y-74,'VERIFIED STRUCTURAL SUBFLOOR / TOP = -S',12)
leader(x+400,y+top*s,1450,850,'P1 CONTINUOUS DECK; SCREW SCHEDULE BY ENGINEER')
leader(bx+300,y+100,1450,770,'F2 2x4 POSTS ALIGNED WITH TOP SUPPORTS')
leader(bx+500,y-35,1450,690,'F3 2x4 BASE PLATE ON VERIFIED STRUCTURAL SUPPORT')
ls(1470,635,['1/2 in. plywood side sheathing proposed for racking.', 'Complete both long faces and ends; support joints.', 'Anchor base to approved blocking / truss load path.', 'No anchors through completed pan membrane.', 'Do not cut/notch trusses without designer approval.'],16,28)
title(x,360,2,'LONGITUDINAL FRAMING SECTION A','NTS VERTICAL BASE DATUM / MEMBER DEPTHS SHOWN; NOT A CUT LIST')
ls(255,255,['CANDIDATE SIZES, NOT VERIFIED CAPACITY: F1/F2/F3 nominal 2x4; P1 3/4 in. deck; P2 1/2 in. side sheathing.', 'Two-person concentrated/edge/lateral load, stability, connections and floor response require engineered verification.', 'S0.0/S1.2: building uses delegated open-web trusses. Building uniform-load criteria do not rate this bench.'],16,28)
ls(1470,350,['SET CUT HEIGHTS AFTER FIELD SURVEY', 'Front top of frame = 18 - T - M.', 'Post length = 18 - T - M - 3.5 + S - 1.5.', 'T = 2.084 in. provisional top build-up.', 'M = actual membrane/bond-coat thickness.', 'S = finish floor above structural bearing datum.'],16,26)
c.showPage()
# sheet3 enlarged section construction stack
head('PENTHOUSE PRIMARY / ASSEMBLY SECTIONS & JUNCTIONS')
x=360;y=520;s=30
# finished side full stepped outline, front right
coords=[(x+.707*s,y),(x+(D-.707)*s,y),(x+(D-.707)*s,y+P*s),(x+D*s,y+P*s),(x+D*s,y+H*s),(x,y+(H+drop)*s),(x,y+P*s),(x+.707*s,y+P*s)]
path(coords,2.2)
# build-up top real layer scale
for a in [.7086614,.8336614,1.3336614,T]:line(x,y+(H+drop-a)*s,x+D*s,y+(H-a)*s,1 if a==1.3336614 else .5)
# side layers and plinth returns schematic exact proposed thickness
for a in [.7086614,.8336614,1.3336614,V]:
 line(x+a*s,y+(H+drop-T)*s,x+a*s,y+(P+a)*s,.5)
 line(x+a*s,y+(P+a)*s,x+(.707+a)*s,y+(P+a)*s,.5)
 line(x+(.707+a)*s,y+(P+a)*s,x+(.707+a)*s,y,.5)
 line(x+(D-a)*s,y+(H-T)*s,x+(D-a)*s,y+(P+a)*s,.5)
 line(x+(D-a)*s,y+(P+a)*s,x+(D-.707-a)*s,y+(P+a)*s,.5)
 line(x+(D-.707-a)*s,y+(P+a)*s,x+(D-.707-a)*s,y,.5)
# upper frame transverse, aligned posts to lower plinth with short transfer cap
fleft=x+V*s;fright=x+(D-V)*s;fbot=y+(H-T-3.5)*s
rect(fleft,fbot,fright-fleft,3.5*s,1.8)
for xx in [x+(.707+V)*s,x+(D-.707-V-3.5)*s]:hatch(xx,y-30,3.5*s,fbot-y+30)
# Continuous furring/backing supports the offset upper side substrate and soffit return.
for xx in [x+V*s,x+(D-.707-V)*s]:
 rect(xx,y+(P+V)*s,.707*s,fbot-y-(P+V)*s,.9)
# rear wall, gap; membrane double dash continuous outer board line schematic
rect(x-90,y-60,25,740,.6)
c.setDash(5,3);line(x+.86*s,y+(H+drop-.86)*s,x+(D-.86)*s,y+(H-.86)*s,1.5)
for a,sign in [(x+.86*s,1),(x+(D-.86)*s,-1)]:
 line(a,y+(H-.86)*s,a,y+(P+.86)*s,1.5);line(a,y+(P+.86)*s,a+sign*.707*s,y+(P+.86)*s,1.5);line(a+sign*.707*s,y+(P+.86)*s,a+sign*.707*s,y-15,1.5)
line(x+1.567*s,y-15,x-60,y-15,1.5);line(x+(D-1.567)*s,y-15,x+D*s+100,y-15,1.5);c.setDash()
dim(x+D*s,y,x+D*s,y+H*s,'18 IN. FINISHED FRONT',65)
leader(x+180,y+(H-.3)*s,1120,1370,'01 - 18 mm TERRAZZO / SELECTED CAP & EDGE FABRICATION')
leader(x+220,y+(H-.77)*s,1120,1305,'02 - 1/8 IN. MORTAR DESIGN ALLOWANCE, ACTUAL TBD')
leader(x+260,y+(H-.86)*s,1120,1240,'03 - CONTINUOUS APPROVED WATER / VAPOR MEMBRANE')
leader(x+300,y+(H-1.1)*s,1120,1175,'04 - 1/2 IN. DUROCK, FASTEN BEFORE MEMBRANE')
leader(x+330,y+(H-1.7)*s,1120,1110,'05 - 3/4 IN. STRUCTURAL PLYWOOD DECK')
leader(x+360,fbot+25,1120,1045,'06 - 2x4 FRAMING CANDIDATE; SLOPED SUPPORT TOP')
leader(x+(D-V)*s,y+P*s+10,1120,980,'07 - 1/2 IN. PLYWOOD SIDES + DUROCK + FINISH')
leader(x+(D-1)*s,y+P*s,1120,915,'08 - RECESSED SOFFIT: FULL SUPPORT + MEMBRANE RETURN')
leader(x+1.567*s,y+30,1120,850,'09 - CONTINUOUS PAN-TO-BENCH TRANSITION')
ls(1140,790,['TOP STACK T = 0.709 + 0.125 + 0.500 + 0.750 = 2.084 IN.', 'SIDE STACK V = 0.709 + 0.125 + 0.500 + 0.500 = 1.834 IN.', 'Add actual membrane/bond coats; these are coordination allowances.', 'Confirm mortar, backer and stone compatibility before fabrication.', 'Set frame/deck slope before waterproofing. No mortar-only slope.', 'Short upper overhang beyond plinth: ~0.707 in. each side.', 'Continuous top cross members bridge this offset to aligned posts.', 'Continuous furring backs upper side sheets and recess returns.', 'Engineer verifies local cantilever, edge load and connections.'],16,28)
title(260,390,1,'TRANSVERSE SECTION B / PROPOSED MATERIAL STACK','5 IN. = 1 FT / GAP EXAGGERATED FOR CLARITY; FLOOR BEARING DATUM UNVERIFIED')
ls(260,310,['REAR WALL / NARROW GAP', 'Modeled clear finish gap ~0.820 in. is not a workable detail yet.', 'Maintain independent bench. Resolve installation access and drainage.', 'Do not conceal unsealed back face or inaccessible dead pocket.', 'Any gap increase needs owner/design coordination.'],16,27)
ls(1140,485,['INSTALLATION / RELEASE SEQUENCE', '1  Survey subfloor, drain route, rear gap and finish thickness.', '2  Engineer blocking/anchors and full two-person load path.', '3  Frame, sheath, slope; complete all substrate fasteners.', '4  Waterproof all faces, underside recess and pan transitions.', '5  Inspect and test to approved system before finish installation.', '6  Fully bed terrazzo; use approved movement joints at changes.', '7  Verify cure/testing requirements and protect completed work.', '', 'Steam classification, membrane brand and installed weight remain HOLD.', 'USG 15 psf finish-system limit is NOT an occupant capacity rating.'],16,27)
c.save()
# apply exact sanitized titleblock
src=fitz.open(p/'R05_content.pdf');template=fitz.open(p/'SHB_exact_ID3_template_sanitized.pdf');o=fitz.open()
for i,sp in enumerate(src):
 pg=o.new_page(width=2592,height=1728);pg.show_pdf_page(pg.rect,template,0);pg.show_pdf_page(pg.rect,src,i)
 pg.insert_textbox(fitz.Rect(2333,332,2431,409),'REVIEW DRAFT\nNOT FOR\nCONSTRUCTION',fontsize=12,align=1,fontname='hebo')
 pg.insert_textbox(fitz.Rect(2345,455,2420,1000),['BENCH / FINISHED SETOUT','BENCH / PROPOSED FRAMING','BENCH / ASSEMBLY DETAILS'][i],fontsize=23,rotate=90,align=1)
 pg.insert_textbox(fitz.Rect(2332,1362,2432,1519),'DRAFT DATE\n2026.11.19\n\nPROJECT 25-012\n651 W BELMONT\n\nREVISION R05',fontsize=12,align=1)
 pg.insert_textbox(fitz.Rect(2332,1545,2432,1617),f'BD1.{i}',fontsize=32,align=1)
o.save(p/'Belmont_Shower_Bench_Construction_Review_R05.pdf',garbage=4,deflate=True)
for i,pg in enumerate(o):pg.get_pixmap(matrix=fitz.Matrix(.55,.55)).save(p/f'R05_page{i+1}.png')
print('R05 created')
