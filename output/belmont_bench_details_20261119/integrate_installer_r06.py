from pathlib import Path
import fitz,sys
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
P=Path(r'E:\Claude\3D-Model-Workflow\output\belmont_bench_details_20261119')
cap=Path(sys.argv[1]); assert cap.is_file()
idx=P/'installer_sources/R06_appendix_index.pdf'
c=Canvas(str(idx),pagesize=(1224,792))
c.setFillColor(HexColor('#203239'));c.setFont('Helvetica-Bold',13);c.drawString(38,750,'651 BELMONT')
c.setFont('Helvetica',9);c.drawRightString(1186,750,'TI-01 R06  |  PRIVATE REVIEW DRAFT  |  19 NOV 2026')
c.setStrokeColor(HexColor('#89969a'));c.line(38,728,1186,728)
c.setFillColor(HexColor('#196361'));c.setFont('Helvetica-Bold',10);c.drawString(38,702,'PENTHOUSE PRIMARY BATH / BENCH COORDINATION')
c.setFillColor(HexColor('#203239'));c.setFont('Helvetica-Bold',30);c.drawString(38,658,'Bench tile installation details')
c.setFont('Helvetica',16);c.drawString(38,625,'Review scope only. Not released for fabrication, installation or ordering.')
rows=[('BD1.0','Finished setout','54 x 17 in seat; 18 in front height; 1-1/2 in clear rear gap.'),('BD1.1','Support coordination','Conceptual framing only. Member sizing, connections and floor load path remain unverified.'),('BD1.2','Finish and waterproofing','Continuous wet/steam assembly, rear access and pan transition require system approval.'),('BD1.3','Terrazzo edge details','Outside corners mitered. Inside return-to-plinth junction square butt with flexible joint.'),('BD1.4','Nominal 24 x 24 tile setout','Three-piece cap, coordinated face joints and trial stock layout; not a cutting ticket.')]
y=575
for code,title,body in rows:
 c.setFillColor(HexColor('#196361'));c.setFont('Helvetica-Bold',13);c.drawString(38,y,code)
 c.setFillColor(HexColor('#203239'));c.setFont('Helvetica-Bold',15);c.drawString(130,y,title)
 c.setFont('Helvetica',12);c.drawString(130,y-22,body)
 c.setStrokeColor(HexColor('#e0e7e5'));c.line(38,y-39,1186,y-39);y-=70
c.setFillColor(HexColor('#853d27'));c.setFont('Helvetica-Bold',13);c.drawString(38,184,'Quantity and selection limits')
c.setFont('Helvetica',12)
for n,t in enumerate(['The 1,682.80 SF package total is historical and not reconciled to the revised bench or open PH selections.', 'No bench tile count is added to the room schedule. The ten-tile stock study excludes returns, waste and spares.', 'Nominal 24 x 24 Turron applies to this bench study only; confirm selected SKU, lot size, finish and thickness.', 'PH primary and powder options remain open. Do not use retained historic images as approved installation direction.']):c.drawString(38,160-n*20,t)
c.setFillColor(HexColor('#203239'));c.setFont('Helvetica',10);c.drawString(38,58,'Bench R09 sheets remain at original 36 x 24 in size. Print at 100% for indicated scales; do not measure reduced copies.')
c.line(38,40,1186,40);c.setFont('Helvetica',8);c.drawString(38,24,'PRIVATE REVIEW / NO CONSTRUCTION OR PROCUREMENT RELEASE');c.drawRightString(1186,24,'TI-01 / 22');c.save()
d=fitz.open(P/'installer_sources/TI01_R06_prepared_base.pdf')
a=fitz.open(cap); assert len(a)==1,'Cap replacement must be one page; review pagination first'
d.delete_page(17);d.insert_pdf(a,start_at=17)
d.insert_pdf(fitz.open(idx));bench=fitz.open(P/'Belmont_Shower_Bench_Construction_Review_R09.pdf');d.insert_pdf(bench)
d.set_toc([[1,'Tile installation review - historical quantities',1],[1,'Room schedules',2],[1,'Penthouse primary - selection hold',12],[1,'Terrazzo wall cap review',18],[1,'Private review records',19],[1,'Bench appendix guide',22],[1,'Bench R09 - unissued coordination',23]]+[[2,'BD1.'+str(i)+' / '+t,23+i] for i,t in enumerate(['Finished setout','Support coordination','Waterproofing','Edge joints','24 x 24 layout'])])
out=P/'651_Belmont_Tile_Installation_TI01_R06_Bench_Cap_Review.pdf';d.save(out,garbage=4,deflate=True)
assert len(d)==27
for i in [0,17,21,22,23,24,25,26]:d[i].get_pixmap(matrix=fitz.Matrix(.55 if i<22 else .35,.55 if i<22 else .35)).save(P/'installer_sources'/f'FINAL_R06_{i+1}.png')
print(str(out));print('Pages',len(d))
