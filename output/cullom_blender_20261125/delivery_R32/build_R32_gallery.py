from pathlib import Path
import csv,html,json,hashlib
root=Path('delivery_R32')
rows=[
('R26 site aerial Option A','R26_Coordinated_Site_Aerial_Option_A.png','R26 | Coordinated site aerial - Garage Option A','Option A; 12x20ft / 240 SF; unselected'),
('R26 site plan Option A','R26_Coordinated_Site_Plan_Option_A.png','R26 | Coordinated site plan - Garage Option A','Option A; 12x20ft / 240 SF; unselected'),
('R26 site aerial Option B','R26_Coordinated_Site_Aerial_Option_B.png','R26 | Coordinated site aerial - Garage Option B','Option B; 20x22ft / 440 SF; unselected'),
('R26 site plan Option B','R26_Coordinated_Site_Plan_Option_B.png','R26 | Coordinated site plan - Garage Option B','Option B; 20x22ft / 440 SF; unselected'),
('Kitchen','kitchen_interior.png','R31 | Kitchen interior','Camera 03 | Kitchen / island; first floor CAD-derived collection'),
('Living and gallery','living_and_gallery_interior.png','R31 | Living and gallery interior','Camera 05 | Living and gallery; first floor CAD-derived collection'),
('Dining','dining_interior.png','R31 | Dining interior','Camera 22 | Native dining assembly; first floor CAD-derived collection'),
('Powder room','powder_room_interior.png','R31 | Powder room interior','Camera 14 | Powder CAD coordination; first floor CAD-derived collection'),
('Primary bedroom','primary_bedroom_interior.png','R31 | Primary bedroom interior','Camera 13 | Primary bedroom CAD coordination; second floor CAD-derived collection'),
('Primary bathroom','primary_bathroom_interior.png','R31 | Primary bathroom interior','Camera 06 | Primary bath and exact Kohler; second floor CAD-derived collection'),
('Bath 2','bath_2_interior.png','R31 | Bath 2 interior','Camera 07 | Bath2 double vanity; second floor CAD-derived collection'),
('Lower level spa vanity','lower_level_spa_vanity_interior.png','R31 | Lower level spa vanity interior','Camera 08 | Lower level spa vanity; lower level CAD-derived collection'),
('Bedroom 1','bedroom_1_interior.png','R31 | Bedroom 1 interior','Camera 17 | Bedroom 1; second floor CAD-derived collection'),
('Bedroom 2','bedroom_2_interior.png','R31 | Bedroom 2 interior','Camera 18 | Bedroom 2; second floor CAD-derived collection'),
('Bedroom 3','bedroom_3_interior.png','R31 | Bedroom 3 interior','Camera 19 | Bedroom 3; second floor CAD-derived collection'),
('Cullom street clear exterior','cullom_street_clear_exterior.png','R31 | Cullom street clear exterior','R28 existing camera CTX | 01 Cullom street; interpreted vegetation and distant massing excluded only in view layer'),
('Oakley frontage clear exterior','oakley_frontage_clear_exterior.png','R31 | Oakley frontage clear exterior','R28 existing camera CTX | 03 Oakley frontage; interpreted vegetation and distant massing excluded only in view layer')]
with (root/'R32_VIEW_PROVENANCE.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['view','image','native_scene','source_basis_and_qualification']);w.writerows(rows)
items=[]
for label,file,scene,basis in rows:
 p=(root/'inspection'/file)
 if not p.exists():raise FileNotFoundError(p)
 b=p.read_bytes();items.append({'label':label,'file':'inspection/'+file,'scene':scene,'basis':basis,'sha256':hashlib.sha256(b).hexdigest().upper(),'bytes':len(b)})
(root/'R32_GALLERY_MANIFEST.json').write_text(json.dumps({'revision':'BL-R32','images':items},indent=2),encoding='utf-8')
parts=[]
for x in items:
 parts.append(f'''<article><h2>{html.escape(x['label'])}</h2><p>{html.escape(x['basis'])}</p><a href="{html.escape(x['file'])}"><img src="{html.escape(x['file'])}" alt="{html.escape(x['label'])}"></a><p class="hash">{x['sha256']} · {x['bytes']:,} bytes</p></article>''')
page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>2300 W Cullom — BL-R32 Presentation Gallery</title><style>body{font:16px/1.45 Arial,sans-serif;margin:2rem;background:#f4f5f6;color:#18202a}header{max-width:1100px;margin:0 auto 2rem}main{max-width:1400px;margin:auto;display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:1.25rem}article{background:white;padding:1rem;border:1px solid #d6dbe0;border-radius:8px}img{width:100%;height:auto;display:block}h2{font-size:1.1rem;margin:.2rem 0 .6rem}.hash{font:11px/1.4 monospace;overflow-wrap:anywhere;color:#5b6470}</style><header><h1>2300 W Cullom Avenue — BL-R32 Presentation Gallery</h1><p>SHB Job 26-030 · 26 November 2026. Native-model review images; not permit or construction documents. Interior perspectives use existing BL-R30 cameras and CAD-derived floor collections. Exterior views suppress vegetation only in their review view layers. Garage options remain unselected.</p></header><main>'''+''.join(parts)+'''</main></html>'''
(root/'R32_IMAGE_GALLERY.html').write_text(page,encoding='utf-8')
print(json.dumps({'images':len(items),'html_bytes':(root/'R32_IMAGE_GALLERY.html').stat().st_size,'csv_bytes':(root/'R32_VIEW_PROVENANCE.csv').stat().st_size,'gallery_manifest_bytes':(root/'R32_GALLERY_MANIFEST.json').stat().st_size},indent=2))
