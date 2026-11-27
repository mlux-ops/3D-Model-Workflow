import pathlib,shutil,hashlib,json,gzip,collections,math
src=pathlib.Path(r'F:\My Drive\2300 W Cullom - Master Library\03_Models\Blender_R01_20261125')
dst=pathlib.Path.cwd()
for f in [src/'native_geometry_R01.json.gz',src/'native_extraction_receipt.json',*list((src/'textures').glob('*'))]:
 rel=f.relative_to(src); o=dst/rel; o.parent.mkdir(exist_ok=True,parents=True)
 with f.open('rb') as a,o.open('wb') as b:shutil.copyfileobj(a,b,1024*1024)
 print(rel,o.stat().st_size,hashlib.sha256(o.read_bytes()).hexdigest(),flush=True)
a=json.load(gzip.open(dst/'native_geometry_R01.json.gz','rt',encoding='utf8'))
defs={x['id']:x for x in a['definitions']}
def mul(a,b):return [sum(a[k*4+r]*b[c*4+k] for k in range(4)) for c in range(4) for r in range(4)]
def pt(t,v):return [sum(t[k*4+r]*v[k] for k in range(3))+t[12+r] for r in range(3)]
def empty():return [[float('inf')]*3,[-float('inf')]*3]
def add(b,p):
 for k in range(3):b[0][k]=min(b[0][k],p[k]);b[1][k]=max(b[1][k],p[k])
def fmt(b):return ' '.join(','.join('%0.2f'%(x/12) for x in p) for p in b) if b[0][0]!=float('inf') else 'none'
def walk(defn,t,vis=True):
 c=collections.Counter();b=empty();vb=empty()
 for f in defn['faces']:
  visible=vis and f['tag_visible'] and not f['hidden']
  c['all']+=len(f['i'])//3
  if visible:c['visible']+=len(f['i'])//3
  for v in f['v']:
   p=pt(t,v);add(b,p)
   if visible:add(vb,p)
 for x in defn['children']:
  cb,cvb,cc=walk(defs[x['def']],mul(t,x['transform']),vis and x['tag_visible'] and not x['hidden'])
  c.update(cc)
  if cb[0][0]!=float('inf'):
   add(b,cb[0]);add(b,cb[1])
  if cvb[0][0]!=float('inf'):
   add(vb,cvb[0]);add(vb,cvb[1])
 return b,vb,c
with (dst/'source_hierarchy_R01.txt').open('w',encoding='utf8') as f:
 for x in a['root']['children']:
  b,v,c=walk(defs[x['def']],x['transform'],x['tag_visible'] and not x['hidden'])
  print(f"ROOT {x['pid']} {x['name']} | {x['tag']} | {dict(c)} | all {fmt(b)} | vis {fmt(v)}",file=f)
  if x['pid'] in [6098101,6098103,6098100,9968323,10021168,9943670,6098099,6934208,9394284]:
   for y in defs[x['def']]['children']:
    t=mul(x['transform'],y['transform']);cb,cv,cc=walk(defs[y['def']],t,x['tag_visible'] and not x['hidden'] and y['tag_visible'] and not y['hidden'])
    print(f"  {y['pid']} {y['name']} | {y['tag']} | {dict(cc)} | {fmt(cv if cc['visible'] else cb)}",file=f)
 print('root faces',len(a['root']['faces']),file=f)
 print('materials:',[(m['id'],m['name'],m.get('color'),m.get('texture'),m.get('metallic'),m.get('roughness')) for m in a['materials']],file=f)
print('HIERARCHY SAVED')

