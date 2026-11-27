import sys,pathlib,json,math,collections,hashlib
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P/'r04_deps'))
from shapely.geometry import Polygon,box,Point,LineString
from shapely.ops import unary_union
from shapely import constrained_delaunay_triangles
A=json.load(open(P/'phase1_geometry_R04.json',encoding='utf8'))
O=P/'delivery_R04';O.mkdir(exist_ok=True)
def poly(q):return Polygon(q['outer'],q.get('holes',[]))
def ps(q):
 if q.is_empty:return []
 if q.geom_type=='Polygon':return [q]
 return [p for p in getattr(q,'geoms',[]) if p.geom_type=='Polygon']
def enc(q):
 return [{'outer':list(p.exterior.coords)[:-1],'holes':[list(h.coords)[:-1] for h in p.interiors],'triangles':[list(t.exterior.coords)[:3] for t in constrained_delaunay_triangles(p).geoms if t.area>1e-7],'area':p.area} for p in ps(q) if p.area>0.005]
def norm(q):return q.buffer(0) if not q.is_valid else q
rf=A['P1_RF']
body=Polygon(next(x['points'] for x in rf['lines'] if x['handle']=='A3'))
assert body.is_valid
ll=box(187.2,44.766,776.7105882352981,350.236)
# Exact source D core (A103 arc 380/381) and lower landing line.
cx,cy=489.030712166172,274.3;ri=27.6;ro=64.104;landing_y=251.05
core=unary_union([Point(cx,cy).buffer(ro,resolution=64).intersection(box(cx-ro,cy,cx+ro,cy+ro)),box(cx-ro,landing_y,cx+ro,cy)])
# The source cut profiles are preserved separately, while display wall volumes close stud layer gaps <4in.
data={'source_zip_sha256':hashlib.sha256((P/'Phase1_DXF_20261125.zip').read_bytes()).hexdigest(),'body':enc(body),'body_nominal_in':[556,307],'body_extents_in':list(body.bounds),'roof_body_depth_in':742.45-186.45,'roof_body_width_in':350.986-44.014,'lower_level_extent_in':list(ll.bounds),'core':enc(core),'core_dimensions':{'cx':cx,'cy':cy,'inside_radius_in':ri,'outside_radius_in':ro,'landing_y':landing_y},'levels':{},'fixtures':[]}
exclude={'P1_1F':set([12,17,18,19,20,21,22,23,24,26]),'P1_2F':set([9,19]),'P1_LL':set([1,2,5,14,18,21])}
elev={'P1_LL':[-62,45,64], 'P1_1F':[64,178,190], 'P1_2F':[190,298.625,299.25]}
# Window gaps taken from intersection with CAD wall cuts; vertical dimensions from A101-A103 annotations.
windows={
'P1_LL':[
('W216','y',188.7,91.723,129.823,12.5,8,32),('W217','y',188.7,134.585,172.685,12.5,8,32),('W218','y',188.7,203.165,241.265,12.5,8,32),('W219','y',188.7,244.094,283.984,12.5,8,32),
('WB01','x',44.766,290.559,325.514,12.5,8,38),('W214','x',44.766,486.061,526.061,12.5,8,38),('W215','x',44.766,534.061,570.494,12.5,8,38),('WB03','x',44.766,610.667,648.05,12.5,8,38),('WB04','x',44.766,656.05,696.05,12.5,8,38),('WB02','xn',350.236,480.981,516.981,12.5,8,36)],
'P1_1F':[
('W101','y',151.2,60.163,186.883,9,64,98),('W104','y',187.2,247.94,311.94,9,104.5,56),('W103','x',44.766,170.28,207.391,9,70,98),('W113','x',44.766,288.502,322.583,9,70,98),('W107','x',44.766,470.781,506.781,9,70,98),('W114','x',44.766,507.285,531.285,9,70,98),('W108','x',44.766,606.254,707.04,9,64,98),('W106','xn',350.236,649.526,688.05,9,104.25,36)],
'P1_2F':[
('W201','y',151.2,61.315,90.842,9,226.625,72),('W211','y',151.2,91.319,119.894,9,226.625,72),('W212','y',151.2,120.37,147.992,9,226.625,72),('W213','y',151.2,148.469,186.569,9,226.625,72),('W203','y',187.2,212.605,275.925,9,190,108.625),
('W202','x',44.766,171.82,204.367,9,226.625,72),('W204','x',44.766,290.987,329.438,9,226.625,72),('W205','x',44.766,350.167,438.141,9,226.625,72),('W206','x',44.766,485.641,543.641,9,226.625,72),('W207','x',44.766,608.18,681.244,9,190,108.625),('W210','x',44.766,682.2,714.2,9,226.625,72),('W209','yn',741.7,213.82,308.2,9,226.625,72),('W208','xn',350.236,662.62,722.62,9,226.625,72)]}
def opening_rect(w):
 mark,axis,fixed,l,h,depth,sill,height=w
 if axis=='x':return box(l,fixed,h,fixed+depth)
 if axis=='xn':return box(l,fixed-depth,h,fixed)
 if axis=='y':return box(fixed,l,fixed+depth,h)
 return box(fixed-depth,l,fixed,h)
# Sunken foyer: schematic region from A102 delineation. Explicit outline reference;
# do not lower unrelated floor. Extents from source line endpoints at x366.38, x437.78 etc.
# Use source polygonized region where available; source dimension +57.125 vs +64.
from shapely.ops import polygonize
foyer_region=box(365,50,465,160)
lines=[LineString(l['points']) for l in A['P1_1F']['lines'] if foyer_region.covers(LineString(l['points']))]
candidates=[p for p in polygonize(unary_union(lines)) if p.area>500]
foyer=None
for p in sorted(candidates,key=lambda p:-p.area):
 if p.covers(Point(437.7807121661721,131.8095)):
  foyer=p;break
if foyer is None:
 # Four boundaries explicitly represented by A102 line 195, 434, 435 and
 # display-divider edge 23C-23E: use the inner sunken field, not whole gallery.
 foyer=box(395.403,56.238,461.901,150.212)
 print('FOYER: source-bound rect, level -6.875in; perimeter construction held')
else: print('FOYER',foyer.bounds,foyer.area)
for k in ['P1_LL','P1_1F','P1_2F']:
 fp=ll if k=='P1_LL' else body
 cs=[poly(c) for i,c in enumerate(A[k]['components']) if i not in exclude[k]]
 raw=norm(unary_union(cs)).intersection(fp)
 wall=norm(raw.buffer(1.9,join_style=2).buffer(-1.9,join_style=2)).intersection(fp)
 # Keep exact wall-cut openings; modeled sill/head separately.
 for w in windows[k]:wall=wall.difference(opening_rect(w))
 wall=norm(wall)
 floor=fp if k=='P1_LL' else fp.difference(core)
 if k=='P1_1F' and foyer is not None:floor=floor.difference(foyer)
 ws=[]
 for w in windows[k]:
  r=opening_rect(w).intersection(fp)
  ws.append({'mark':w[0],'axis':w[1],'fixed':w[2],'start':w[3],'end':w[4],'depth':w[5],'sill':w[6],'height':w[7],'polygon':enc(r),'source':'A101-A103 CAD cut interval + vertical window schedule; size conflicts remain held'})
 data['levels'][k]={'floor':enc(floor),'walls':enc(wall),'cut':enc(raw),'windows':ws,'elev':elev[k],'wall_area_sqft':wall.area/144}
 if k=='P1_1F' and foyer is not None:data['levels'][k]['foyer']=enc(foyer)
 print(k,'wall area',wall.area/144,'floor',floor.area/144,'components',len(ps(wall)))
# Roof actual cut hatches: A2 parapet; 4FC+890 enclosure outer ring; 525/527/529 mechanical partition.
def hatch(k,h):return unary_union([poly(p) for v in A[k]['hatches'] if v['handle']==h for p in v['polygons']])
parapet=hatch('P1_RF','A2')
dog=unary_union([hatch('P1_RF',h) for h in ['4FC','890']])
mech=unary_union([hatch('P1_RF',h) for h in ['525','527','529']])
# Enclosure footprint exact outside faces from DXF. Its north line overlaps the roof parapet.
dogfp=box(*dog.bounds)
screen=unary_union([hatch('P1_RF',h) for h in ['138','13A']])
roofdeck=body.difference(core)
# Split roof halves for piecewise-linear exact ridge and eave surface; source roof paver heights.
ridge=(44.014+350.986)/2
roofhalves=[roofdeck.intersection(box(-1e4,-1e4,1e4,ridge)),roofdeck.intersection(box(-1e4,ridge,1e4,1e4))]
data['roof']={'deck':[enc(q) for q in roofhalves],'ridge_y':ridge,'parapet':enc(parapet),'doghouse_walls':enc(dog),'mechanical_partition':enc(mech),'doghouse_footprint':enc(dogfp),'doghouse_floor':enc(dogfp.difference(core)),'doghouse_bounds_in':list(dogfp.bounds),'doghouse_area_sqft':dogfp.area/144,'screen':enc(screen),'nominal_dimensions_in':[185.375,153.75],'elev':{'ceiling':298.625,'truss':299.25,'sheathing_eave':316,'sheathing_ridge':319.1875,'walking_eave':327.25,'walking_ridge':330.4375,'parapet_top':376,'doghouse_floor':327.25,'doghouse_roof':447.25}}
print('ROOF',data['roof']['doghouse_bounds_in'],data['roof']['doghouse_area_sqft'])
# Drawing-derived plan furniture footprints, retained as schematic geometry, not production cabinetry.
# Exact observed plan polygon bounds from A102/103/A101. Heights carry prior R03 nominal 36in countertop intent.
data['cabinetry']=[
 {'name':'Primary double vanity','level':'P1_2F','rect':[196.179,199.904,289.895,219.906],'centers':[[236.386,210.1905],[270.992,210.1905]],'cutout':[15.73,12.573],'orientation':0,'sku':'K-2882-0','source':'A103 sink outlines 580-587,58D-594; exact bowl at symbol center; cutout schematic only'},
 {'name':'Bath 2 double vanity','level':'P1_2F','rect':[450.951,53.955,571.691,81.093],'centers':[[472.761,63.186],[549.8795,63.186]],'cutout':[17.0,11.43],'orientation':0,'sku':'K-2882-0','source':'A103 sink outlines 59D-5A4,5A9-5B0; exact bowl at symbol center; cutout schematic only'},
 {'name':'Lower level Bath 3 double vanity','level':'P1_LL','rect':[591.555,270.78,651.22,293.5],'centers':[[607.285,282.30],[633.3955,282.30]],'cutout':[12.584,13.20],'orientation':0,'sku':'K-2882-0','source':'A101 source polygonized sink footprints; exact bowl at symbol center; cutout schematic only'},
 {'name':'Bath 1 vanity - basin fit hold','level':'P1_2F','rect':[592.787,277.8,607.862,308.98],'centers':[],'sku':'K-2882-0','source':'A103 shallow vanity; 15.075in available depth < 15.61in manufacturer envelope; no placed exact bowl'},
 {'name':'Powder vanity - exact basin fit study','level':'P1_1F','rect':[556.565,249.3,594.963,275.0],'centers':[[572.312,266.95]],'cutout':[15.73,13.2],'orientation':0,'sku':'K-2882-0','source':'A102 cabinet outline & symbol; basin moved 1.206in toward front from symbol center to fit exact outer envelope; schematic fit only, installation template held'}]
# Provide geometry triangulations for cabinetry with top cutouts based on plan symbol, without asserting fabrication.
for c in data['cabinetry']:
 r=box(*c['rect']);holes=[]
 for x,y in c['centers']:
  w,dep=c['cutout'];holes.append(box(x-w/2,y-dep/2,x+w/2,y+dep/2).buffer(-1.0).buffer(1.0))
 c['base']=enc(r);c['top']=enc(r.difference(unary_union(holes)))
 # bowl clearance cavity in top 8in of cabinet; physical supports/cutout held.
 c['shell']=enc(r.difference(r.buffer(-.75)))
 # Ensure exact selected bowl outer bbox physically fits footprint, not collision certification.
 c['bowls_fit_envelope']=all(r.covers(box(x-19.8156/2,y-15.6106/2,x+19.8156/2,y+15.6106/2)) for x,y in c['centers'])
 print(c['name'],c['bowls_fit_envelope'])
# Tub symbol compressed in reduced drawing, exact manufacturer model shifts 2.1in east (explicit design study).
data['tub']={'source_symbol_bounds':[201.85,240.645,246.227,267.894],'source_center':[224.0385,254.2695],'placement_center':[226.15,254.2695],'reason':'Exact 60.2244in x 34.2242in tub would intersect west wall at source symbol center. 2.1115in x translation is schematic fit study, not installed rough-in.'}
# Reconstruct source kitchen island and runs from connected CAD outlines, preserving plan footprint and R03 finish intent.
# Exact island outline: bounds obtained from plan, source line groups round corners. Use polygon with rounded dining edge.
data['kitchen']={'island':{'bounds':[259.1,222.187,342.994,280.984],'sink':[274.621,258.784,306.081,277.984]},'north_run':[196.179,316.984,374.452,340.984],'west_run':[196.179,272.5,217.572,316.984],'wetbar':[618.35,251.5,732.7,275.0]}
island=box(*data['kitchen']['island']['bounds'])
data['kitchen']['island']['top']=enc(island.difference(box(*data['kitchen']['island']['sink'])))
data['kitchen']['island']['base']=enc(island)
# All exact source linework is retained as nonrendering reference per level.
data['references']={k:{'lines':a['lines'],'notes':[n for n in a['notes'] if len(n['text'])<300]} for k,a in A.items()}
(O/'phase1_schematic_geometry.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf8')
print('PREPARED',O/'phase1_schematic_geometry.json')

