import pathlib,sys,json,math
P=pathlib.Path(__file__).parent;sys.path.insert(0,str(P/'r04_deps'))
from shapely.geometry import Polygon,box,Point,LineString
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
G=json.loads((P/'delivery_R04'/'phase1_schematic_geometry.json').read_text());Q=json.loads((P/'delivery_R06'/'placement_studies.json').read_text())
def u(ps):return unary_union([Polygon(p['outer'],p['holes']) for p in ps])
def enc(q):
 q=q.buffer(0);ps=[q] if q.geom_type=='Polygon' else [x for x in getattr(q,'geoms',[]) if x.geom_type=='Polygon']
 return [{'outer':list(p.exterior.coords)[:-1],'holes':[list(h.coords)[:-1] for h in p.interiors],'triangles':[list(t.exterior.coords)[:3] for t in constrained_delaunay_triangles(p).geoms if t.area>1e-7],'area':p.area} for p in ps if p.area>.005]
O=P/'delivery_R07';O.mkdir(exist_ok=True)
# Rear stair as actual Nov25 tread footprint: 8 x 11 inch treads, 40 in clear, 9 risers to grade.
# The 3ft nominal top landing is a genuine source hold; no shifted partition.
rear=box(630.88,299.542,718.88,339.538);f=u(G['levels']['P1_1F']['floor']);wall=u(G['levels']['P1_1F']['walls'])
out={'rear':{'rect':list(rear.bounds),'floor_overlap_sq_in':f.intersection(rear).area,'wall_overlap_sq_in':wall.intersection(rear).area,'floor':enc(f.difference(rear)),'risers':9,'rise_in':64/9,'tread_in':11,'source':'A102 84E-862, 863-8AF, DN9R; 64in first floor to grade; 36in top landing vs 40in width, C64/D00 held. No powder wall move or code release.'}}
# Check actual mirror support: candidate rectangle 24in wide, 36in high at existing legacy mirror lower edge 9.28ft - 5.68ft = 43.2in AFF.
# Source mirror schedule MR-01, qty and wall/finish only where supported. Avoid windows and walls without verified backing.
out['mirrors']=[]
for rec in G['cabinetry']:
 k=rec['level']; name=rec['name'];r=rec['rect'];w=u(G['levels'][k]['walls']); f=u(G['levels'][k]['floor'])
 if name.startswith('Primary'):edges=[('ymin',r[1])]
 elif name.startswith('Bath 2'):edges=[('ymin',r[1])]
 elif name.startswith('Lower'):edges=[('ymax',r[3])]
 elif name.startswith('Powder'):edges=[('ymin',r[1]),('xmax',r[2]),('xmin',r[0])]
 else:continue
 for i,(x,y) in enumerate(rec['centers']):
  for side,b in edges:
   # search actual wall plane within 6in of nominal back edge; normal toward basin.
   a=x if side.startswith('y') else y
   if side.startswith('x') and not (r[3]-r[1]>=24):continue
   normal=1 if side.endswith('min') else -1
   candidates=[]
   for off in [i*.125 for i in range(-48,49)]:
    v=b+off
    line=LineString([(a-12,v-normal*.15),(a+12,v-normal*.15)]) if side.startswith('y') else LineString([(v-normal*.15,a-12),(v-normal*.15,a+12)])
    front=LineString([(a-12,v+normal*.25),(a+12,v+normal*.25)]) if side.startswith('y') else LineString([(v+normal*.25,a-12),(v+normal*.25,a+12)])
    if w.buffer(.02).covers(line) and f.buffer(.02).covers(front) and front.intersection(w).length<.1:
     # Window plan overlap with mirror 24in span; hold any window interference.
     conflict=False
     for win in G['levels'][k]['windows']:
      wp=u(win['polygon'])
      if wp.distance(line)<1 and win['sill']<G['levels'][k]['elev'][0]+79.2 and win['sill']+win['height']>G['levels'][k]['elev'][0]+43.2:conflict=True
     if not conflict:candidates.append((abs(off),v))
   if candidates:
    _,v=min(candidates);out['mirrors'].append({'room':name,'index':i,'level':k,'side':side,'wall':v,'center':a,'size':[24,36],'lower_aff':43.2,'status':'MR-01 24x36 schedule, frame to match fittings; provisional wall placement, height inherited from Nov22; vendor/product/attachment held'});break
# Primary glass: actual A103 linework, not conflicting annotated 72in dimension.
glass=box(196.223,298.9,238.169,299.38);shower=box(196.17,298.9,259.038,340.96)
out['shower']={'glass_bounds':list(glass.bounds),'plan_bounds':list(shower.bounds),'actual_size':[62.868,42.06],'glass_length':41.946,'glass_height':81,'glass_wall_overlap':glass.intersection(u(G['levels']['P1_2F']['walls'])).area,'source':'A103 9FD-A00 glass rectangle, 60A-60F shower footprint, C77/D03 72x42 conflicts; 81in glass height from R03 native; source plan geometry controls study, pan/glass installation held'}
# WC conflict: show minimum rigid translation fit study relative to old anchor; no automatic actual location.
out['wc_bath2']={}
for q in Q['wc']:
 if q['name']!='Bath 2 WC':continue
 k=q['level'];floor=u(G['levels'][k]['floor']);wall=u(G['levels'][k]['walls'])
 x,y=q['anchor'];a=math.radians(q['angle']);w=q['width'];d=q['depth']; candidates=[]
 for i in range(-48,49):
  for j in range(-24,25):
   X=x+i*.125;Y=y+j*.125
   p=Polygon([(X+U*math.cos(a)-V*math.sin(a),Y+U*math.sin(a)+V*math.cos(a)) for U,V in [(-w/2,0),(w/2,0),(w/2,d),(-w/2,d)]])
   if floor.buffer(.02).covers(p) and p.intersection(wall).area<.1:
    candidates.append((math.hypot(i*.125,j*.125),X,Y))
 out['wc_bath2']={'prior_anchor':q['anchor'],'prior_overlap_sq_in':q['overlap_sq_in'],'minimum_shift':min(candidates) if candidates else None,'status':'Fit study only: no fixture installed, no partition change, actual flange/carrier/clearances held'}
# Persist actual source registration and finish intent.
(O/'R07_geometry.json').write_text(json.dumps(out,indent=2));print('REAR', {k:v for k,v in out['rear'].items() if k!='floor'});print('MIRRORS',out['mirrors']);print('SHOWER',out['shower']);print('WC',out['wc_bath2'])

