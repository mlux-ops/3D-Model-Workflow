from pathlib import Path
import fitz
p=Path(r'E:\Claude\3D-Model-Workflow\output\belmont_bench_details_20261119')
src=fitz.open(r'C:\Users\cowey\attachments\4b921393-74eb-465f-9003-5ccb194b0f6f\25-012 651 W- Belmont_Issue for Construction_bfp.pdf')
t=fitz.open();t.insert_pdf(src,from_page=6,to_page=6);a=t[0]
# Remove content and all signed/issued identity; retain exact source border, revision grid and SHB logo.
a.add_redact_annot(fitz.Rect(124,80,2325,1641),fill=(1,1,1))
a.add_redact_annot(fitz.Rect(2329,309,2460,423),fill=(1,1,1))
a.apply_redactions(images=2,graphics=2)
for b in a.get_text('blocks'):
 if b[0]>2325: a.add_redact_annot(fitz.Rect(b[:4]),fill=(1,1,1))
a.apply_redactions(images=0,graphics=0)
a.add_redact_annot(fitz.Rect(2330,1358,2434,1528),fill=(1,1,1));a.apply_redactions(images=0,graphics=0)
a.draw_line((2437.0664,306.7587),(2437.0664,1620.787),width=.5)
a.draw_line((197.72351,111.14734),(197.72351,1610.83472),width=.5)
t.save(p/'SHB_exact_ID3_template_sanitized.pdf',garbage=4,deflate=True)
old=fitz.open(p/'Belmont_Shower_Bench_Review_R03.pdf');out=fitz.open()
titles=['BENCH / PROPOSED HEIGHT','BENCH / MEASURED GEOMETRY','BENCH / FRAMING REVIEW','BENCH / WET ASSEMBLY','BENCH / SOURCE COORDINATION']
nums=['BD0.0','BD0.1','BD0.2','BD0.3','BD0.4']
def txt(pg,x,y,s,size=17,bold=False):pg.insert_text((x,y),s,fontsize=size,fontname='hebo' if bold else 'helv')
def lines(pg,x,y,ls,size=17,dy=28):
 for i,s in enumerate(ls):txt(pg,x,y+i*dy,s,size)
def page(n):
 pg=out.new_page(width=2592,height=1728);pg.show_pdf_page(pg.rect,t,0)
 pg.insert_textbox(fitz.Rect(2333,332,2431,409),'REVIEW DRAFT\nNOT FOR\nCONSTRUCTION',fontsize=12,align=1,fontname='hebo')
 pg.insert_textbox(fitz.Rect(2345,455,2420,1000),titles[n],fontsize=23,rotate=90,align=1)
 pg.insert_textbox(fitz.Rect(2332,1362,2432,1519),'DRAFT DATE\n2026.11.19\n\nPROJECT 25-012\n651 W BELMONT\n\nREVISION R04',fontsize=12,align=1)
 pg.insert_textbox(fitz.Rect(2332,1545,2432,1617),nums[n],fontsize=32,align=1)
 return pg
for n in range(4):
 pg=page(n);clip=fitz.Rect(110,110,2220,1625) if n==3 else fitz.Rect(145,110,2265,1625);dx=90 if n==3 else 55;dest=clip+(dx,0,dx,0)
 pg.show_pdf_page(dest,old,n,clip=clip)
 if n==1:txt(pg,210,155,'EXISTING MODEL REFERENCE ONLY / PROPOSED HEIGHT ON BD0.0',21,True)
 # Honest revision marker; old original-measurement sheet remains reference only.
 txt(pg,210,1630,'R04 | EXACT ID3.0 BORDER REUSED | SEE BD0.4 FOR OFFICIAL STRUCTURAL SOURCE COORDINATION',10)
pg=page(4)
txt(pg,210,155,'PROJECT STRUCTURE / BENCH COORDINATION',28,True)
lines(pg,210,197,['Official Belmont framing establishes the floor system, not a designed shower bench.','Use these references to coordinate the bench support and anchorage before fabrication.'],19,30)
struct=fitz.open(p/'framing_zip_sources'/'33_651_W_Belmont_city_released_stamped_set_EXCERPT.pdf')
for sp in struct:sp.remove_rotation()
# Exact excerpts, without engineering stamp or titleblock, labeled as references only.
pg.show_pdf_page(fitz.Rect(220,300,1450,720),struct,5,clip=fitz.Rect(650,180,2310,810))
txt(pg,220,750,'1  S1.2 / A - FOURTH FLOOR FRAMING (REFERENCE EXCERPT, NTS)',17,True)
pg.show_pdf_page(fitz.Rect(1550,300,2200,720),struct,8,clip=fitz.Rect(2020,45,2290,395))
txt(pg,1550,750,'2  S3.0 / 7 - FLOOR SUPPORT CONTEXT, NTS',15,True)
lines(pg,220,805,['APPLY TO THIS BENCH', '1. Verify actual truss direction, location and approved shop drawings below PH bath bench.', '2. Coordinate blocking and bench anchors with structural engineer / truss designer.', '3. Carry seat loads through aligned supports and blocking to verified structural members.', '4. Do not cut, drill or notch truss components or add unapproved concentrated loads.', '5. Keep bench anchorage independent of finish tile, mortar beds and foam shower trays.'],18,32)
lines(pg,1550,805,['DO NOT COPY AS BENCH CONNECTIONS','S3.0 / 7 illustrates a building ledger and','truss-to-masonry assembly. Its anchors,','ledger and blocking sizes are NOT a','bench fastening schedule.','No other-project details adopted.'],18,32)
txt(pg,220,1065,'LOAD / WET-ASSEMBLY HOLD POINTS',20,True)
lines(pg,220,1105,['S0.0 lists 4th-floor typical 40 psf live / 20 psf dead load. These uniform floor criteria are not a bench capacity rating.', 'Bench design must check two occupants, concentrated edge/lateral loads, full finish weight, anchorage and floor response.', 'No final member sizes or fastener schedule are established by the supplied excerpt. Engineering review remains required.', 'TB-03 identifies 18 mm Riad Turron with generic waterproofing. No project-selected membrane has been verified.', 'USG candidate has a 15 psf finish-system limit, not a person-load limit. Obtain certified installed finish weight and system approval.', 'Rear finished gap is only about 0.820 in. in the model. Resolve membrane access, drainage and cleaning before fabrication.'],17,30)
txt(pg,220,1330,'SOURCE / REVISION CONTROL',20,True)
lines(pg,220,1370,['Template: ID3.0, PH primary, BFP plot 15 Nov 2026; Drive file modified 16 Nov. Newest applicable PH sheet located.', 'ZIP PH ID3.0 was exported 24 Sep. The later Nov 13 simplex sheet is not the PH bathroom. No newer PH sheet found in targeted search.', 'Structural reference: city-released excerpt S0.0, S1.2 and S3.0; permit / correction dates Feb-Mar 2026, not the later cover date.', 'This R04 reuses exact vector border and logo, removes the original seal/issued status, and preserves 18 in. front seat proposal.', 'Native geometry remains unchanged. Measured BD0.1 is existing-condition reference; BD0.0 governs proposed height.'],15,27)
links=[('BFP architectural source','https://drive.google.com/file/d/1xS0mKwTfWguifrEFDMemGgXEllizCCMU/view'),('City-released structural source','https://drive.google.com/file/d/1-6tN6mN3g58m5CmDycjGs6oqs9TsPwxO/view')]
for j,(label,url) in enumerate(links):
 x=220+j*900;txt(pg,x,1560,label+' [link]',14);pg.insert_link({'kind':fitz.LINK_URI,'from':fitz.Rect(x,1540,x+600,1566),'uri':url})
out.save(p/'Belmont_Shower_Bench_Review_R04.pdf',garbage=4,deflate=True)
for i,a in enumerate(out):a.get_pixmap(matrix=fitz.Matrix(.45,.45)).save(p/f'R04_page{i+1}.png')
print('Saved',len(out),'pages')
