import bpy,sys,json,hashlib,pathlib
out=pathlib.Path(sys.argv[-1])
d={'scenes':[]}
for sc in bpy.data.scenes:
 x={'name':sc.name,'revision':sc.get('revision'),'objects':len(sc.objects),'meshes':sum(o.type=='MESH' for o in sc.objects),'cameras':sum(o.type=='CAMERA' for o in sc.objects),'collections':[]}
 for c in sc.collection.children:
  objs=list(c.all_objects)
  x['collections'].append({'name':c.name,'objects':len(objs),'meshes':sum(o.type=='MESH' for o in objs)})
 if sc.name.startswith('01 | Phase1') or sc.get('revision','').startswith('BL-R18'):
  x['objects_detail']=[]
  for o in sc.objects:
   if o.type!='MESH':continue
   me=o.data
   h=hashlib.sha256()
   for v in me.vertices:
    h.update(('%0.6f,%0.6f,%0.6f;'%(v.co.x,v.co.y,v.co.z)).encode())
   for f in me.polygons:h.update((','.join(map(str,f.vertices))+';').encode())
   x['objects_detail'].append({'name':o.name,'verts':len(me.vertices),'faces':len(me.polygons),'mesh_hash':h.hexdigest(),'matrix':[round(v,7) for row in o.matrix_world for v in row],'materials':[m.name if m else None for m in me.materials],'hidden':o.hide_get()})
 d['scenes'].append(x)
d['images']=[{'name':i.name,'packed':bool(i.packed_file),'size':list(i.size)} for i in bpy.data.images if i.source=='FILE']
d['libraries']=[l.filepath for l in bpy.data.libraries]
out.write_text(json.dumps(d,indent=2))
print('DUMPED',out,len(d['scenes']),flush=True)

