import sys,pathlib,json,math
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P/'r04_deps'))
from shapely.geometry import Polygon,box
from shapely.ops import unary_union
G=json.loads((P/'delivery_R04'/'phase1_schematic_geometry.json').read_text())
a=json.loads((P/'section_diagnostics.json').read_text())
def union(q):return unary_union([Polygon(p['outer'],p['holes']) for p in q])
floor=union(G['levels']['P1_2F']['floor']); walls=union(G['levels']['P1_2F']['walls'])
available=floor.difference(walls)
groups=[
 ('Primary bedroom',['9878612','9878644','9878676','9878708','9878740'],[160,54,330,192],'south'),
 ('Bedroom 3',['9731299','9731331','9731363'],[337,54,445,193],'west'),
 ('Bedroom 2',['9879508','9879540','9879572'],[576,54,731,176],'east'),
 ('Bedroom 1',['9879284','9879316','9879348','9879380'],[608,178,731,341],'north')]
out=[]
for room,ids,rect,side in groups:
 obs=[o for o in a['objects'] if o['path'].split('/')[-1] in ids];assert len(obs)==len(ids)
 lo=[min(o['bounds_ft'][0][j]*12 for o in obs) for j in range(3)]
 hi=[max(o['bounds_ft'][1][j]*12 for o in obs) for j in range(3)]
 region=box(*rect).intersection(available).buffer(-.25)
 cx=(rect[0]+rect[2])/2;cy=(rect[1]+rect[3])/2
 w=hi[0]-lo[0];h=hi[1]-lo[1]
 ideal=[cx-w/2,cy-h/2]
 if side=='south':ideal[1]=rect[1]+1.5
 if side=='north':ideal[1]=rect[3]-h-1.5
 if side=='west':ideal[0]=rect[0]+1.5
 if side=='east':ideal[0]=rect[2]-w-1.5
 options=[]
 for i in range(math.ceil(rect[0]),math.floor(rect[2]-w)+1):
  for j in range(math.ceil(rect[1]),math.floor(rect[3]-h)+1):
   if region.covers(box(i,j,i+w,j+h)):
    options.append(((i-ideal[0])**2+(j-ideal[1])**2,i,j))
 if options:
  _,x,y=min(options);shift=[x-lo[0],y-lo[1],190-lo[2]]
  out.append(dict(room=room,objects=[o['name'] for o in obs],source_bounds_in=[lo,hi],target_bounds_in=[[x,y,190],[x+w,y+h,190+hi[2]-lo[2]]],translation_in=shift,source='R03 exact legacy furniture meshes, rigid translation to November25 CAD room, provisional furniture layout'))
 else:print('HELD furniture',room,lo,hi)
# Kitchen hood and cooktop: source actual mesh size carried rigidly. Center on source A102 cooktop symbol;
# old dimensions do not match the compressed CAD symbol, so fit study only, not selection approval.
ids=['9396356','9584048','9584080','9584112','9584144']
obs=[o for o in a['objects'] if o['path'].split('/')[-1] in ids];assert len(obs)==len(ids)
center=290.0; source_center=(19.85+22.85)/2*12
shift=[center-source_center,340.984-27*12,100-8.75*12]
out.append(dict(room='Kitchen cooktop/hood study',objects=[o['name'] for o in obs],translation_in=shift,source='R03 exact legacy design meshes; centered on A102 cooktop symbol; actual appliance SKU and hood geometry held; no scaling.'))
# Check final fit of AP wall gap. The earlier nominal envelope included the bowl only.
wcs=[]
for q in json.loads((P/'delivery_R05'/'correction_geometry.json').read_text())['wc']:
 p=q.copy();k=q['level'];x,y=q['anchor'];a=math.radians(q['angle']);w=q['width'];d=q['depth']+(.0625 if q['kind']=='AP' else 0)
 envelope=Polygon([(x+u*math.cos(a)-v*math.sin(a),y+u*math.sin(a)+v*math.cos(a)) for u,v in [(-w/2,0),(w/2,0),(w/2,d),(-w/2,d)]])
 p['fit_with_wall_gap']=union(G['levels'][k]['floor']).buffer(.1).covers(envelope) and envelope.intersection(union(G['levels'][k]['walls'])).area<1
 p['overlap_sq_in']=envelope.intersection(union(G['levels'][k]['walls'])).area;wcs.append(p)
O=P/'delivery_R06';O.mkdir(exist_ok=True);(O/'placement_studies.json').write_text(json.dumps({'furniture':out,'wc':wcs},indent=2))
print('FURNITURE',[(x['room'],x.get('target_bounds_in'),x['translation_in']) for x in out]);print('WC',[(x['name'],x['fit_with_wall_gap'],x['overlap_sq_in']) for x in wcs])

