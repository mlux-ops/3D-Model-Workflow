import pathlib,json,math,hashlib
from shapely.geometry import Polygon,box,LineString
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
P=pathlib.Path(__file__).resolve().parent; O=P/'delivery_R11'; O.mkdir(exist_ok=True)
G=json.loads((P/'delivery_R04/phase1_schematic_geometry.json').read_text())
A=json.loads((P/'phase1_geometry_R04.json').read_text())
Q=json.loads((P/'delivery_R07/R07_geometry.json').read_text())
N=json.loads((P/'delivery_R10/R10_refinement_receipt.json').read_text())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'delivery_R10'/N['file'])==N['sha256']=='d06798af6d01be026aed3998e4715156ceec7ff5f83ca256d5197faead9a2150'
def u(ps):return unary_union([Polygon(p['outer'],p.get('holes',[])) for p in ps])
old=u(Q['rear']['floor']); walls=u(G['levels']['P1_1F']['walls'])
x,y,X,Y=Q['rear']['rect']
edge=next(l for l in A['P1_1F']['lines'] if l['handle']=='148')
line=LineString(edge['points']); end=line.bounds[0]
assert abs(end-732.7)<1e-7 and abs(line.bounds[0]-line.bounds[2])<1e-7 and line.bounds[1]<=y and line.bounds[3]>=Y
extension=box(X,y,end,Y); removed=old.intersection(extension); new=old.difference(extension)
assert abs(removed.area-extension.area)<1e-5 and walls.intersection(extension).area<1e-7
assert abs(old.area-new.area-removed.area)<1e-6 and new.is_valid
def encode(q):
    parts=[q] if q.geom_type=='Polygon' else list(q.geoms)
    return [{'outer':list(p.exterior.coords)[:-1],'holes':[list(h.coords)[:-1] for h in p.interiors],'triangles':[list(t.exterior.coords)[:3] for t in constrained_delaunay_triangles(p).geoms if t.area>1e-7],'area':p.area} for p in parts if p.area>.005]
win=next(w for w in G['levels']['P1_2F']['windows'] if w['mark']=='W206')
van=next(c for c in G['cabinetry'] if c['name']=='Bath 2 double vanity')
spans=[]
for i,(cx,cy) in enumerate(van['centers']):
    l,r=cx-12,cx+12
    overlap=max(0,min(r,win['end'])-max(l,win['start']))
    spans.append({'index':i+1,'center':[cx,cy],'mirror_x_in':[l,r],'glazing_overlap_in':overlap,'nearest_gap_in':max(0,win['start']-r,l-win['end']),'mirror_aff_in':[43.2,79.2]})
# Cross-section through top-landing travel axis: source note 36in; model clear face is different.
mid=(y+Y)/2
inter=walls.intersection(LineString([(590,mid),(x,mid)]))
part=inter.bounds[2]; landing=x-part
sh=Q['shower']; sh_area=sh['actual_size'][0]*sh['actual_size'][1]
R={'source_R10_sha256':N['sha256'],'source_CAD_sha256':G['source_zip_sha256'],'rear':{'original_rect_in':Q['rear']['rect'],'corrected_rect_in':[x,y,end,Y],'extension_rect_in':list(extension.bounds),'A102_line_148':edge,'original_slab_area_sq_in':old.area,'new_slab_area_sq_in':new.area,'removed_area_sq_in':removed.area,'removed_area_sqft':removed.area/144,'wall_overlap_sq_in':walls.intersection(extension).area,'floor':encode(new),'landing_measurement':{'section_y_in':mid,'partition_face_x_in':part,'top_riser_x_in':x,'drawn_clear_length_in':landing,'source_annotation_in':36,'stair_width_in':Y-y,'difference_to_40_in':40-landing,'not_approved':True}},'W206':{'opening':{k:win[k] for k in ('mark','start','end','fixed','depth','sill','height')},'mirror_envelopes':spans,'vanity_rect_in':van['rect'],'status':'Nominal horizontal mirror overlap analysis only; left has less than 1in jamb margin, right overlaps glazing; no verified wall-plane attachment, sash motion or faucet rough-in. No visible unsupported fitting.'},'shower':{'drawn_bounds_in':sh['plan_bounds'],'drawn_size_in':sh['actual_size'],'drawn_area_sq_in':sh_area,'annotated_size_in':[72,42],'nominal_recess_in':1.5,'drawn_uncovered_glass_line_in':sh['actual_size'][0]-sh['glass_length'],'glass_length_in':sh['glass_length'],'status':'Hidden diagnostic witness only; no approved recess extents, slope, truss cut or pan.'}}
(O/'R11_geometry.json').write_text(json.dumps(R,indent=2),encoding='utf8')
print('REAR', {k:v for k,v in R['rear'].items() if k!='floor'})
print('W206',R['W206'])
print('SHOWER',R['shower'])

