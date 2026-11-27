import pathlib,sys,json,math
P=pathlib.Path(__file__).parent;sys.path.insert(0,str(P/'r04_deps'))
from shapely.geometry import Polygon,box,Point,LineString
from shapely.ops import unary_union
G=json.loads((P/'delivery_R04'/'phase1_schematic_geometry.json').read_text()); A=json.loads((P/'section_diagnostics.json').read_text())
O=P/'delivery_R08';O.mkdir(exist_ok=True)
def u(ps):return unary_union([Polygon(p['outer'],p['holes']) for p in ps])
avail={k:u(v['floor']).difference(u(v['walls'])) for k,v in G['levels'].items()}
# Keep R07 rear stair and foyer openings excluded from furniture area.
R7=json.loads((P/'delivery_R07'/'R07_geometry.json').read_text())
avail['P1_1F']=avail['P1_1F'].difference(box(*R7['rear']['rect']))
obs=[x for x in A['objects'] if x['path'].startswith('root/9394284/9397122/')]
assert len(obs)==18,len(obs)
lo=[min(x['bounds_ft'][0][i]*12 for x in obs) for i in range(3)];hi=[max(x['bounds_ft'][1][i]*12 for x in obs) for i in range(3)]
w,h=hi[0]-lo[0],hi[1]-lo[1]
region=avail['P1_1F'].intersection(box(162,55,340,193))
choices=[]
for x in range(166,math.floor(340-w)+1):
 for y in range(58,math.floor(193-h)+1):
  if region.covers(box(x-2,y-2,x+w+2,y+h+2)):choices.append(((x-199)**2+(y-86)**2,x,y))
assert choices
_,x,y=min(choices);out={'dining':{'objects':[q['name'] for q in obs],'translation_in':[x-lo[0],y-lo[1],64-lo[2]],'bounds':[x,y,x+w,y+h],'source':'18 exact legacy table/chair components, rigid translation into A102 dining room; visual furniture layout only.'},'furniture':[],'fittings':[]}
# Room-specific furniture studies; no FF&E selection or circulation approval.
# Every item is checked against actual floor and wall geometry, kept inside named room zone.
for level,zone,name,r,kind in [
 ('P1_1F',[480,55,730,195],'Living sofa',[625,65,714,101],'sofa'),
 ('P1_1F',[480,55,730,195],'Living coffee table',[648,119,695,143],'table'),
 ('P1_1F',[480,55,730,195],'Living lounge chair',[674,158,707,190],'chair'),
 ('P1_1F',[480,55,730,195],'Living rug',[615,106,727,181],'rug'),
 ('P1_LL',[335,61,565,188],'Rec sofa',[391,66,479,101],'sofa'),
 ('P1_LL',[335,61,565,188],'Rec coffee table',[411,120,461,145],'table'),
 ('P1_LL',[335,61,565,188],'Rec rug',[380,105,495,170],'rug')]:
 p=box(*r)
 if avail[level].intersection(box(*zone)).covers(p):
  out['furniture'].append({'level':level,'name':name,'rect':r,'kind':kind,'status':'Proposed visualization furniture only; dimensions study within CAD room zone; no selected SKU or certified circulation.'})
 else: print('HELD',name)
# Brizo verified manufacturer product page: actual spout reach/configuration.
# Establish centerline projection into actual basin plan envelope; wall face comes from R07 mirror studies.
specs={'Primary':('T65875LF-GLLHP-ECO',8.5,2.6875,'GL','three',8.0),
 'Powder':('T65767LF-BLLHP-ECO',9.0,2.375,'BL','two',None),
 'Lower':('T65735LF-SL-ECO',8.75,3.4375,'SL','one',None)}
for rec in G['cabinetry']:
 nm=rec['name'];key=next((k for k in specs if nm.startswith(k)),None)
 if not key:continue
 sku,reach,height,finish,config,cc=specs[key];r=rec['rect'];level=rec['level']
 face=199.904 if key=='Primary' else 257.355 if key=='Powder' else 293.5
 n=-1 if key=='Lower' else 1;wall=u(G['levels'][level]['walls'])
 for i,(x,y) in enumerate(rec['centers']):
  # Source basin actual footprint width/depth: 19.8156 x 15.6106in. Require outlet inside its plan.
  tip=Point(x,face+n*reach)
  inlet=Point(x,face-n*.12)
  q=box(x-19.8156/2,y-15.6106/2,x+19.8156/2,y+15.6106/2)
  support=wall.buffer(.05).covers(inlet)
  if q.buffer(-.5).covers(tip) and support:
   out['fittings'].append(dict(room=nm,index=i,level=level,center=[x,y],wall_y=face,normal=n,sku=sku,reach=reach,height=height,finish=finish,config=config,centers=cc,source='https://www.brizo.com/bath/product/'+sku,status='Dimension-bounded silhouette study, NOT manufacturer mesh; 6in nominal above countertop for visual coordination only; handle, wall rough, drain and mounting height held.'))
  else:print('HELD fitting',nm,i,'support',support,'tip',q.covers(tip))
# Kitchen deck-mounted faucet: published 7-1/8 reach, 21-1/2 max height; proposed articulated position.
r=G['kitchen']['island']['bounds'];s=G['kitchen']['island']['sink'];x=(s[0]+s[2])/2;y=s[1]-3
if box(*r).covers(Point(x,y)) and box(*s).covers(Point(x,y+7.125)):
 out['kitchen_faucet']={'center':[x,y],'reach':7.125,'max_height':21.5,'max_arm_reach':10.5,'sku':'63143LF-GL','source':'https://www.brizo.com/kitchen/product/63143LF-GL','status':'Provisional deck center, reach study into CAD sink outline; exact CAD and mounting/clearance held'}
(O/'R08_placement.json').write_text(json.dumps(out,indent=2))
print('PLACEMENTS',[(q['name'],q['rect']) for q in out['furniture']],'dining',out['dining']['bounds'],'fittings',[(q['room'],q['index'],q['sku']) for q in out['fittings']], 'kitchen',out.get('kitchen_faucet'))

