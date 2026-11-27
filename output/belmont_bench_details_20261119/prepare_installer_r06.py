from pathlib import Path
import fitz
p=Path(r'E:\Claude\3D-Model-Workflow\output\belmont_bench_details_20261119')
s=fitz.open(p/'installer_sources/TI01_R05_original.pdf')
def replace(pg,needle,text):
 for r in pg.search_for(needle):
  pg.add_redact_annot(r,fill=(1,1,1));pg.apply_redactions(images=0,graphics=0)
  pg.insert_text((r.x0,r.y1-3),text,fontsize=9,fontname='helv')
def block(pg,rc,text,fs=11):
 r=fitz.Rect(rc);pg.add_redact_annot(r,fill=(1,1,1));pg.apply_redactions(images=0,graphics=0)
 z=pg.insert_textbox(r,text,fontsize=fs,fontname='helv',color=(.38,.12,.08))
 assert z>=0,(rc,z)
for pg in s:
 block(pg,(910,18,1190,56),'TILE INSTALLATION / TI-01 R06\n19 NOV 2026 | PRIVATE REVIEW DRAFT | NOT ISSUED',9)

# Main original SF label is replaced precisely rather than quietly adding bench quantities.
replace(s[0],'Scheduled tile surface, before waste','HISTORICAL ALLOWANCE - NOT RECONCILED')
block(s[0],(38,678,1186,722),'R06 adds the PH bench tile details at the end. The 1,682.80 SF total is retained only for comparison; it is not a final current bid quantity. PH buyer selections remain open. Owner supplies finish tile, Schluter products and grout.',11)
block(s[3],(38,682,1186,708),'HOLD: PH primary/powder selections are superseded for review by TS-23, pending buyer decision. Historical quantities remain; do not order or release these options. Bench 24 x 24 Turron is addressed separately in appended details.',10)
block(s[11],(858,275,1186,330),'HISTORICAL ROOM SCHEME ONLY. TS-23 buyer selection remains open. Do not treat the colored Pigments baseline or images as released installation direction. Bench: see R09 appendix.',10)
block(s[14],(858,236,1186,290),'HISTORICAL SCHEME ONLY. TS-23 supersedes the earlier option review; buyer selection remains open. Sails Cream and the 33.48 SF allowance are not a current finish release.',11)
block(s[17],(38,139,1186,160),'TP-F1: historical candidate only. Not the bench plinth detail. Wall finish/cap choice and manufacturer approval remain OPEN.',10)
block(s[18],(634,325,1186,380),'PH primary and powder: current TS-23 buyer review remains undecided. Retained R05 schedules/images are historical only. Bench details now use 24 x 24 Turron; no room-wide product substitution or new quantity is implied.',11)
block(s[18],(634,419,1186,484),'Scope risks remain. Reconcile selected room areas, ceiling differences and bench finish surfaces before release. The prior 6.62 SF model-top note is superseded by the appended revised bench geometry; do not add it to the total.',11)
s.save(p/'installer_sources/TI01_R06_prepared_base.pdf',garbage=4,deflate=True)
for i in [0,3,11,14,18]:s[i].get_pixmap(matrix=fitz.Matrix(.6,.6)).save(p/f'installer_sources/R06_check_{i+1}.png')
print('Prepared private base; bench R09 not yet integrated.')

