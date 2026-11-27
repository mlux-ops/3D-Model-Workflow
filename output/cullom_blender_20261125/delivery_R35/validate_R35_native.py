import bpy,os,json,hashlib,datetime
blend=bpy.data.filepath; root=os.path.dirname(blend); reports=os.path.join(root,'reports'); renders=os.path.join(root,'renders'); os.makedirs(reports,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
missing=[]; images=[]
for im in bpy.data.images:
 rec={'name':im.name,'source':im.source,'packed':bool(im.packed_file)}
 if im.source not in {'GENERATED','VIEWER'} and im.filepath:
  p=bpy.path.abspath(im.filepath,library=im.library); rec['path']=p; rec['exists']=os.path.isfile(p)
  if not rec['exists'] and not im.packed_file: missing.append(rec)
 images.append(rec)
fonts=[]; missing_fonts=[]
for f in bpy.data.fonts:
 builtin=f.filepath=='<builtin>'; p=None if builtin else bpy.path.abspath(f.filepath,library=f.library); ok=builtin or os.path.isfile(p)
 fonts.append({'name':f.name,'path':f.filepath,'exists':ok})
 if not ok and not getattr(f,'packed_file',None): missing_fonts.append({'name':f.name,'path':f.filepath})
scenes=[]
for s in bpy.data.scenes:
 scenes.append({'name':s.name,'objects':len(s.objects),'camera':s.camera.name if s.camera else None,'engine':s.render.engine,'resolution':[s.render.resolution_x,s.render.resolution_y]})
render_files=[]
for fn in sorted(os.listdir(renders)):
 p=os.path.join(renders,fn)
 if fn.lower().endswith('.png'): render_files.append({'file':fn,'bytes':os.path.getsize(p),'sha256':sha(p)})
report={'project':'2300 W Cullom Avenue','job':'26-030','revision':'BL-R35','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'blender_version':bpy.app.version_string,'blend_path':blend,'blend_bytes':os.path.getsize(blend),'blend_sha256':sha(blend),'counts':{'scenes':len(bpy.data.scenes),'objects':len(bpy.data.objects),'meshes':len(bpy.data.meshes),'mesh_objects':sum(1 for o in bpy.data.objects if o.type=='MESH'),'materials':len(bpy.data.materials),'images':len(bpy.data.images),'collections':len(bpy.data.collections),'cameras':len(bpy.data.cameras),'r35_scenes':sum(1 for s in bpy.data.scenes if s.name.startswith('R35 |'))},'scenes':scenes,'missing_unpacked_images':missing,'missing_fonts':missing_fonts,'linked_libraries':[bpy.path.abspath(l.filepath) for l in bpy.data.libraries],'images':images,'fonts':fonts,'renders':render_files}
out=os.path.join(reports,'R35_NATIVE_QA_R01.json')
with open(out,'w',encoding='utf-8') as f: json.dump(report,f,indent=2)
print('R35_QA',out); print('COUNTS',json.dumps(report['counts'])); print('MISSING_IMAGES',len(missing),'MISSING_FONTS',len(missing_fonts),'LINKED_LIBRARIES',len(report['linked_libraries']),'RENDERS',len(render_files)); print('BLEND_SHA256',report['blend_sha256'])
