"""Phase21 native-reusable furniture asset catalog from actual .uasset and R02 mesh receipt."""
from pathlib import Path
import re,json,collections,hashlib,datetime
ROOT=Path(__file__).resolve().parent
DOCS=ROOT.parents[2]
PROJECT=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content')
SOURCE=DOCS/'review/phase21/R02_NATIVE_FURNITURE_ASSET_AND_BOUNDS_MANIFEST.json'
REUSE=PROJECT/'Wieland1529/Interiors/Meshes'
patterns=(
 ('living_sofa',('sofa','bulky_')),
 ('accent_chair',('loungechair','design-chair-lounge','chair-lounge','barrow')),
 ('dining_chair',('diningchair','dsr_sidechair','dsr_side')),
 ('bed',('furniture_bed_',)),
 ('nightstand',('night_stand','nightstand')),
 ('coffee_table',('coffeetable','lowovalsegmented','centre_table')),
 ('outdoor_table',('outdoordiningtable',)),
 ('rug',('rug-dots','rug_dots')),
 ('side_seating',('footstool','zip_seat')),
 ('indoor_dining_table',('diningtable',)),
 ('stool',('tripodstool',)),
)
def category(s):
 s=s.lower()
 for key,words in patterns:
  if any(w in s for w in words):return key
 return None
d=json.loads(SOURCE.read_text(encoding='utf-8'))
size_by_mesh=collections.defaultdict(list)
uses=collections.Counter()
for actor in d['actors']:
 for c in actor.get('components',[]):
  mesh=(c.get('mesh') or '').split('.')[0]
  if mesh:
   uses[mesh]+=1
   ext=actor.get('bounds_extent_cm')
   if ext and len(ext)==3:
    size_by_mesh[mesh].append([round(float(e)*2,2) for e in ext])
rows=[]
for f in sorted(REUSE.glob('*.uasset')):
 cat=category(f.stem)
 if not cat:continue
 obj='/Game/Wieland1529/Interiors/Meshes/'+f.stem
 measurements=size_by_mesh.get(obj,[])
 vals=measurements[:1]
 rows.append({'asset_path':obj,'category':cat,'ue_native_saved_asset':True,
   'source_mesh_file':str(f),'source_mesh_file_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),
   'disk_bytes':f.stat().st_size,'source_in_scene_actor_uses':uses.get(obj,0),
   'source_installed_bounds_cm_example':vals[0] if vals else None,
   'size_authority':'R02 original actor AABB, world axis aligned may rotate' if vals else 'mesh dimensions require native readback',
   'new_phase21_actor_placements':0,'preserve_existing_asset':True})
out=ROOT/'R02_REUSABLE_NATIVE_FURNITURE_ASSET_CATALOG.json'
if out.exists():raise RuntimeError('Do not overwrite existing catalog')
out.write_text(json.dumps({'schema':'phase21.native_furniture_library.r02','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'source_R02_sha':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
 'source_level':'/Game/Wieland1529/L_Site_M4','role':'Existing native geometry, reused by new Phase21 actors only; original actors remain owned',
 'source_meshes':rows,'category_counts':dict(collections.Counter(x['category'] for x in rows)),
 'scene_placement_count':0},indent=2)+'\n',encoding='utf-8')
print('NATIVE_REUSE_ASSETS',len(rows),dict(collections.Counter(x['category'] for x in rows)))
for x in rows[:35]:print(x['category'],x['asset_path'],x['source_installed_bounds_cm_example'])
