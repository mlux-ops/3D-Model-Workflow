import pathlib,json,hashlib
from shapely.geometry import Polygon,box,LineString,Point
from shapely.ops import unary_union
from shapely.affinity import translate
from shapely import constrained_delaunay_triangles
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_R12';O.mkdir(exist_ok=True)
N=json.loads((P/'delivery_R11/R11_refinement_receipt.json').read_text())
assert hashlib.sha256((P/'delivery_R11'/N['file']).read_bytes()).hexdigest()==N['sha256']
G=json.loads((P/'delivery_R04/phase1_schematic_geometry.json').read_text())
r=next(c for c in G['cabinetry'] if c['name']=='Bath 2 double vanity');w=next(w for w in G['levels']['P1_2F']['windows'] if w['mark']=='W206')
l,old=r['centers']; a,b,c,d=r['rect']; gap=w['start']-(l[0]+12); new=[w['end']+gap+12,old[1]];dx=new[0]-old[0]
assert gap>0 and abs(dx-6.6415)<1e-7
top=unary_union([Polygon(q['outer'],q['holes']) for q in r['top']]);assert top.geom_type=='Polygon' and len(top.interiors)==2
holes=sorted([Polygon(h) for h in top.interiors],key=lambda x:x.centroid.x)
assert abs(holes[1].centroid.x-old[0])<1e-6
newhole=translate(holes[1],xoff=dx); newtop=Polygon(top.exterior.coords,[holes[0].exterior.coords,newhole.exterior.coords]);assert newtop.is_valid and abs(top.area-newtop.area)<1e-6
size=json.loads((P/'delivery_R04/R04_build_receipt.json').read_text())['exact_manufacturer_dimensions_in']['K-2882-0']
env=lambda center:box(center[0]-size[0]/2,center[1]-size[1]/2,center[0]+size[0]/2,center[1]+size[1]/2)
body=box(*r['rect']);shell=unary_union([Polygon(q['outer'],q['holes']) for q in r['shell']]);walls=unary_union([Polygon(q['outer'],q['holes']) for q in G['levels']['P1_2F']['walls']])
assert body.covers(env(new)) and shell.intersection(env(new)).area<1e-8 and walls.intersection(env(new)).area<1e-8
assert body.covers(newhole) and newhole.intersection(holes[0]).area==0
yp=w['fixed']+w['depth'];# nominal CAD opening's room-side plane; actual finish, jamb and sash operation held
def dims(center):
 x,y=center
 mirror=[x-12,x+12];trim=[x-7,x+7]
 def overlap(span):return max(0,min(span[1],w['end'])-max(span[0],w['start']))
 def distance(span):return max(0,w['start']-span[1],span[0]-w['end'])
 return {'center':center,'mirror_x':mirror,'mirror_opening_overlap':overlap(mirror),'mirror_gap':distance(mirror),'trim_x':trim,'trim_nominal_opening_overlap':overlap(trim),'trim_nominal_gap':distance(trim),'hole_centers_x':[x-4,x,x+4],'hole_diameter_in':1.5,'spout_tip_plan_y':yp+8.5,'basin_center_y':y,'nominal_spout_tip_minus_basin_center_y':yp+8.5-y,'bowl_bbox':list(env(center).bounds)}
# Test nominal mirror and trim spans on source wall; no operation/rough-in fit claim.
candidate=dims(new)
assert candidate['mirror_opening_overlap']==candidate['trim_nominal_opening_overlap']==0
for span in [candidate['mirror_x'],candidate['trim_x']]:
 line=LineString([(span[0],yp-.1),(span[1],yp-.1)])
 assert walls.buffer(.002).covers(line)
def enc(poly):
 return [{'outer':list(poly.exterior.coords)[:-1],'holes':[list(h.coords)[:-1] for h in poly.interiors],'triangles':[list(t.exterior.coords)[:3] for t in constrained_delaunay_triangles(poly).geoms if t.area>1e-7],'area':poly.area}]
out={'source_R11_sha256':N['sha256'],'source_product':'Brizo T65886LF-NK-ECO + R65800; exact finish retained','references':{'product':'https://www.brizo.com/bath/product/T65886LF-NK-ECO','spec':'https://media.brizo.com/SpecSheet/BSP-L-T65886LF-ECO%20Rev%20B.pdf','manual':'https://media.brizo.com/MandI/92167%20Rev%20F.pdf','manufacturer_revA_mirror':'https://s1.img-b.com/build.com/mediabase/specifications/brizo/1372124/brizo_t65886lf-eco_specification_sheet.pdf','access_note':'Manufacturer web text verified; PDF screenshot fetch and local binary request unavailable. Older manufacturer Rev A copy explicitly identifies 14in overall horizontal dimension. Current manufacturer install manual nominal 4in hole spacing, 1.5in bores; 7-7/8 actual center noted in Rev A. No exact 3D fitting or install heights.'},'window_x':[w['start'],w['end']],'window_sill_aff':w['sill']-190,'wall_plane_y':yp,'vanity_rect':r['rect'],'left':dims(l),'right_baseline':dims(old),'right_option':candidate,'right_shift_x_in':dx,'right_bowl_margin_to_counter_end_in':c-env(new).bounds[2],'right_bowl_margin_to_cavity_inner_face_in':c-.75-env(new).bounds[2],'source_bowl_dimensions_in':size,'right_bowl_shell_overlap_sq_in':shell.intersection(env(new)).area,'right_bowl_wall_overlap_sq_in':walls.intersection(env(new)).area,'source_cutout_area_sq_in':holes[1].area,'candidate_cutout_area_sq_in':newhole.area,'top':enc(newtop),'old_top_area_sq_in':top.area,'new_top_area_sq_in':newtop.area,'status':'UNAPPROVED geometric alternative only. Rigid right bowl and original schematic cutout shift together to equal nominal left/right mirror jamb gap. No faucet height, rough-in, sash opening, support, water landing, fabrication or plumbing release.'}
(O/'BATH2_OPTION_GEOMETRY_R12.json').write_text(json.dumps(out,indent=2),encoding='utf8')
print(json.dumps({k:v for k,v in out.items() if k not in ['top','references']},indent=2))

