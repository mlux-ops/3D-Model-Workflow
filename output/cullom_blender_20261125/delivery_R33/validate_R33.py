import bpy,json,os,hashlib
p=bpy.data.filepath
scenes=[{'name':s.name,'objects':len(s.objects),'camera':s.camera.name if s.camera else None,'engine':s.render.engine,'samples':getattr(s.eevee,'taa_render_samples',None) if hasattr(s,'eevee') else None,'raytracing':getattr(s.eevee,'use_raytracing',None) if hasattr(s,'eevee') else None,'resolution':[s.render.resolution_x,s.render.resolution_y]} for s in bpy.data.scenes]
objects=list(bpy.data.objects)
imgs=[{'name':i.name,'packed':bool(i.packed_file),'size':list(i.size)} for i in bpy.data.images]
colls=[{'name':c.name,'objects':len(c.objects)} for c in bpy.data.collections if 'R33' in c.name]
r={'file':p,'blender':bpy.app.version_string,'scenes_total':len(scenes),'scenes_R33':[s for s in scenes if s['name'].startswith('R33 |')],'objects_total':len(objects),'meshes':sum(o.type=='MESH' for o in objects),'materials':len(bpy.data.materials),'images':imgs,'R33_collections':colls,'scene_names':[s['name'] for s in scenes]}
out=os.path.join(os.path.dirname(p),'reports','R33_NATIVE_VALIDATION.json');os.makedirs(os.path.dirname(out),exist_ok=True);open(out,'w').write(json.dumps(r,indent=2));print(json.dumps({'scenes_total':r['scenes_total'],'scenes_R33':len(r['scenes_R33']),'objects_total':r['objects_total'],'meshes':r['meshes'],'materials':r['materials'],'images':len(imgs),'R33_collections':colls},indent=2))
