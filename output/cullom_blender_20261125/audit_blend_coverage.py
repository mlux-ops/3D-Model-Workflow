import bpy,json,pathlib,hashlib,math
from mathutils import Vector
out=pathlib.Path(__file__).resolve().parent
d={'file':bpy.data.filepath,'scenes':[],'images':[],'materials':[],'libraries':[],'unlinked_objects':[]}
for sc in bpy.data.scenes:
 s={'name':sc.name,'revision':sc.get('revision'),'objects':len(sc.objects),'types':{},'collections':[],'objects_detail':[]}
 for o in sc.objects:
  s['types'][o.type]=s['types'].get(o.type,0)+1
 def walk(c,depth=0):
  objs=list(c.objects)
  s['collections'].append({'name':c.name,'depth':depth,'objects':len(objs),'types':{t:sum(o.type==t for o in objs) for t in set(o.type for o in objs)},'hide_render':c.hide_render,'hide_viewport':c.hide_viewport,'children':[x.name for x in c.children]})
  for ch in c.children:walk(ch,depth+1)
 for c in sc.collection.children:walk(c,0)
 for o in sc.objects:
  if o.type not in {'MESH','CURVE','FONT','EMPTY','CAMERA','LIGHT'}:continue
  b=[o.matrix_world@Vector(c) for c in o.bound_box]
  mn=[min(v[i] for v in b) for i in range(3)];mx=[max(v[i] for v in b) for i in range(3)]
  x={'name':o.name,'type':o.type,'data':o.data.name if o.data else None,'collections':sorted(c.name for c in o.users_collection),'parent':o.parent.name if o.parent else None,'loc':[round(v,6) for v in o.location],'rot':[round(v,6) for v in o.rotation_euler],'scale':[round(v,6) for v in o.scale],'bounds_world':[mn,mx],'hidden_viewport':o.hide_viewport,'hidden_render':o.hide_render,'hidden_get':o.hide_get(),'display_type':o.display_type,'materials':[m.name if m else None for m in getattr(o.data,'materials',[])],'props':{k:o[k] for k in o.keys() if k!='_RNA_UI'}}
  if o.type=='MESH':x.update({'verts':len(o.data.vertices),'edges':len(o.data.edges),'faces':len(o.data.polygons),'triangles':sum(max(0,len(f.vertices)-2) for f in o.data.polygons),'loose':sum(len(e.vertices)==0 for e in o.data.edges)})
  s['objects_detail'].append(x)
 d['scenes'].append(s)
for im in bpy.data.images:
 if im.source=='FILE' or im.packed_file:d['images'].append({'name':im.name,'source':im.source,'size':list(im.size),'packed':bool(im.packed_file),'filepath':im.filepath,'format':im.file_format})
for m in bpy.data.materials:d['materials'].append({'name':m.name,'nodes':m.use_nodes,'diffuse':[round(v,4) for v in m.diffuse_color]})
d['libraries']=[{'filepath':l.filepath,'packed':l.packed_file is not None} for l in bpy.data.libraries]
used=set(o.name for s in bpy.data.scenes for o in s.objects)
d['unlinked_objects']=[o.name for o in bpy.data.objects if o.name not in used]
(out/('scene_coverage_'+pathlib.Path(bpy.data.filepath).stem+'.json')).write_text(json.dumps(d,indent=2,default=str),encoding='utf8')
print('SCENE_AUDIT',[(s['name'],s['objects'],s['types'],len(s['collections'])) for s in d['scenes']],'images',len(d['images']),'materials',len(d['materials']),'libraries',d['libraries'],flush=True)

