import bpy,pathlib,json,hashlib,numpy as np
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R06';B=P/'delivery_CONTEXT_R01';N=json.loads((O/'R18_build_receipt.json').read_text());S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R18-CTX-R06');root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'));base={r['id']:r for r in json.load(open(B/'CONTEXT_GEOMETRY_R01.json'))['buildings']};byid={o['source_id']:o for o in root.all_objects if o.get('source_id') is not None};old=(P/'build_context_R15.py').read_text();FT=.3048;exec(old[old.index('def front_dir('):old.index('def facade_groups(')]);exec(old[old.index('def facade_groups('):old.index('# Solid architectural detail boxes')]);exec(old[old.index('def addbox('):old.index('mats=[mat[k]')])
white=bpy.data.materials.get('R14 CTX | R15 painted trim off white');glass=bpy.data.materials.get('R14 CTX | R15 contextual window glass');dark=bpy.data.materials.get('R14 CTX | R15 dark painted trim');assert white and glass and dark
D=bpy.data.collections.new('18 | R18 observed front window group interpretations');root.children.link(D)
def mesh(name,faces,mats,mi):
 verts=[];polys=[];idx={}
 for f in faces:
  q=[]
  for v in f:
   k=tuple(round(float(x)*FT,7) for x in v)
   if k not in idx:idx[k]=len(verts);verts.append(k)
   q.append(idx[k])
  polys.append(q)
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],polys);me.update()
 for m in mats:me.materials.append(m)
 for p,i in zip(me.polygons,mi):p.material_index=i
 o=bpy.data.objects.new(name,me);D.objects.link(o);return o
rec=[]
for ident in [567176,567189]:
 r=base[ident];o=byid[ident];g=max(facade_groups(o,front_dir(r)),key=lambda a:a['front']);lo,hi=g['lo'],g['hi'];w=hi-lo
 gr=min(g['limits'](float(x))[0] for x in np.linspace(lo+.1,hi-.1,7));top=min(g['limits'](float(x))[1] for x in np.linspace(lo+.1,hi-.1,7))
 faces=[];mi=[]
 # Window groups are scaled to the visible wall width; exact sash layouts remain interpretive.
 upper=(gr+top)*.58
 for zc,count,ww,hh in [(upper,3,min(3.3,w*.20),4.1),(gr+6.2,2,min(3.0,w*.19),3.7)]:
  span=count*ww+(count-1)*max(.75,w*.045);start=(lo+hi-span)/2
  for j in range(count):
   a=start+j*(ww+max(.75,w*.045));b=a+ww;z0=zc-hh/2;z1=zc+hh/2
   if not all(g['limits'](float(t)) is not None and z0>g['limits'](float(t))[0]+.2 and z1<g['limits'](float(t))[1]-.2 for t in np.linspace(a-.2,b+.2,5)):continue
   addbox(faces,mi,g,a-.18,b+.18,z0-.18,z1+.18,.04,.28,0)
   addbox(faces,mi,g,a,b,z0,z1,.29,.34,1)
   addbox(faces,mi,g,a+.06,b-.06,zc-.045,zc+.045,.35,.39,0)
   addbox(faces,mi,g,(a+b)/2-.035,(a+b)/2+.035,z0+.06,z1-.06,.35,.39,0)
   addbox(faces,mi,g,a-.25,b+.25,z0-.26,z0-.12,.04,.31,0)
 ob=mesh('R18 | '+r['address']+' | photo-scale window grouping interpretation',faces,[white,glass],mi);ob['source_building_id']=ident;ob['basis']='Listing photo establishes broad upper window group and multiple front windows; individual opening positions, counts and dimensions are visual interpretation; no survey.'
 rec.append({'id':ident,'address':r['address'],'window_faces':len(faces)})
N['window_refinements']=rec;N['sha256']='';N['bytes']=0
f=O/N['file'];bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True);N['sha256']=hashlib.sha256(f.read_bytes()).hexdigest();N['bytes']=f.stat().st_size;(O/'R18_build_receipt.json').write_text(json.dumps(N,indent=2));print('WINDOWS',rec,N['bytes'],N['sha256'],flush=True)

