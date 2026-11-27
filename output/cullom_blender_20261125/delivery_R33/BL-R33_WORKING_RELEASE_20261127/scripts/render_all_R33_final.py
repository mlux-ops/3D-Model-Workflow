import bpy,os,re,json
p=bpy.data.filepath; root=os.path.dirname(p); out=os.path.join(root,'renders'); os.makedirs(out,exist_ok=True)
scenes=[s for s in bpy.data.scenes if s.name.startswith('R33 |') and s.camera]
records=[]
for s in scenes:
    name=s.name.split('|',1)[1].strip()
    fn=re.sub(r'[^a-z0-9]+','_',name.lower()).strip('_')+'.png'
    s.render.filepath=os.path.join(out,fn)
    bpy.context.window.scene=s
    bpy.context.view_layer.update()
    bpy.ops.render.render(write_still=True)
    records.append({'scene':s.name,'file':fn,'resolution':[s.render.resolution_x,s.render.resolution_y],'engine':s.render.engine})
open(os.path.join(root,'reports','R33_FINAL_RENDER_REGISTER.json'),'w',encoding='utf-8').write(json.dumps(records,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=p)
print('RENDERED',len(records),'R33 scenes')
