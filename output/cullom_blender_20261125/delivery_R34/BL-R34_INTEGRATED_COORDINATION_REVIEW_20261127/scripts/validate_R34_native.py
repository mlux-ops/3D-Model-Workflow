import bpy, os, json, hashlib, datetime

blend=bpy.data.filepath
root=os.path.dirname(blend)
report_dir=os.path.join(root,'reports')
render_dir=os.path.join(root,'renders')
os.makedirs(report_dir,exist_ok=True)

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for c in iter(lambda:f.read(1024*1024),b''): h.update(c)
    return h.hexdigest()

scenes=[]
for s in bpy.data.scenes:
    scenes.append({'name':s.name,'objects':len(s.objects),'camera':s.camera.name if s.camera else None,'engine':s.render.engine,'resolution':[s.render.resolution_x,s.render.resolution_y]})

missing_images=[]
images=[]
for im in bpy.data.images:
    rec={'name':im.name,'source':im.source,'packed':bool(im.packed_file)}
    if im.source not in {'GENERATED','VIEWER'} and im.filepath:
        p=bpy.path.abspath(im.filepath,library=im.library)
        rec['resolved_path']=p; rec['exists']=os.path.isfile(p)
        if not rec['exists'] and not im.packed_file: missing_images.append(rec)
    images.append(rec)

fonts=[]; missing_fonts=[]
for f in bpy.data.fonts:
    builtin=f.filepath=='<builtin>'
    p=None if builtin else bpy.path.abspath(f.filepath,library=f.library)
    rec={'name':f.name,'filepath':f.filepath,'builtin':builtin,'exists':builtin or os.path.isfile(p)}
    fonts.append(rec)
    if not rec['exists'] and not getattr(f,'packed_file',None): missing_fonts.append(rec)

missing_renders=[]
for fn in os.listdir(render_dir):
    if fn.lower().endswith('.png') and not os.path.isfile(os.path.join(render_dir,fn)): missing_renders.append(fn)

report={
 'project':'2300 W Cullom Avenue','job':'26-030','release':'BL-R34','time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'blender_version':bpy.app.version_string,'blend_path':blend,'blend_bytes':os.path.getsize(blend),'blend_sha256':sha(blend),
 'counts':{'scenes':len(bpy.data.scenes),'r34_scenes':sum(1 for s in bpy.data.scenes if s.name.startswith('R34 |')),'objects':len(bpy.data.objects),'mesh_objects':sum(1 for o in bpy.data.objects if o.type=='MESH'),'mesh_datablocks':len(bpy.data.meshes),'materials':len(bpy.data.materials),'images':len(bpy.data.images),'collections':len(bpy.data.collections),'cameras':len(bpy.data.cameras)},
 'scenes_without_camera':[s.name for s in bpy.data.scenes if s.name.startswith(('R33 |','R34 |')) and s.camera is None],
 'scenes':scenes,'images':images,'missing_unpacked_images':missing_images,'fonts':fonts,'missing_fonts':missing_fonts,
 'linked_libraries':[bpy.path.abspath(l.filepath) for l in bpy.data.libraries],
 'render_files':[{'file':fn,'bytes':os.path.getsize(os.path.join(render_dir,fn)),'sha256':sha(os.path.join(render_dir,fn))} for fn in sorted(os.listdir(render_dir)) if fn.lower().endswith('.png')],
 'baseline_R32_immutable_path':os.path.normpath(os.path.join(root,'..','delivery_R32','Cullom_Phase1_R32_Interior_Exterior_Presentation.blend')),
}
out=os.path.join(report_dir,'R34_NATIVE_QA_R01.json')
with open(out,'w',encoding='utf-8') as f: json.dump(report,f,indent=2)
print('R34_QA',out)
print('COUNTS',json.dumps(report['counts']))
print('MISSING_IMAGES',len(missing_images),'MISSING_FONTS',len(missing_fonts),'LINKED_LIBRARIES',len(report['linked_libraries']),'SCENES_NO_CAMERA',report['scenes_without_camera'])
print('RENDERS',len(report['render_files']))
