import bpy,json
out={'scenes':[],'materials':[],'lights':[],'camera':[],'eevee_props':[],'worlds':[]}
for s in bpy.data.scenes:
 if s.name.startswith('R31 |') or s.name.startswith('R28 |'):
  bpy.context.window.scene=s
  s.view_layers.update()
  out['scenes'].append({'name':s.name,'cam':s.camera.name if s.camera else None,'camloc':list(s.camera.matrix_world.translation) if s.camera else None,'camrot':list(s.camera.matrix_world.to_euler()) if s.camera else None,'engine':s.render.engine,'samples':getattr(s.eevee,'taa_render_samples',None) if hasattr(s,'eevee') else None,'resolution':[s.render.resolution_x,s.render.resolution_y],'exposure':s.view_settings.exposure,'gamma':s.view_settings.gamma,'look':s.view_settings.look,'view':s.view_settings.view_transform,'world':s.world.name if s.world else None})
for m in bpy.data.materials:
 if any(k in m.name.lower() for k in ['wall','oak','wood','tile','marble','glass','concrete','metal','paint','cabinet','white','stone','fabric','upholstery']):
  p=m.node_tree.nodes.get('Principled BSDF') if m.use_nodes and m.node_tree else None
  out['materials'].append({'name':m.name,'color':list(m.diffuse_color),'rough':p.inputs['Roughness'].default_value if p and 'Roughness' in p.inputs else None,'metal':p.inputs['Metallic'].default_value if p and 'Metallic' in p.inputs else None,'alpha':p.inputs['Alpha'].default_value if p and 'Alpha' in p.inputs else None,'nodes':[n.bl_idname for n in m.node_tree.nodes] if m.use_nodes and m.node_tree else []})
for o in bpy.data.objects:
 if o.type=='LIGHT': out['lights'].append({'name':o.name,'loc':list(o.matrix_world.translation),'rot':list(o.matrix_world.to_euler()),'type':o.data.type,'energy':o.data.energy,'shape':getattr(o.data,'shape',None),'size':getattr(o.data,'size',None),'size_y':getattr(o.data,'size_y',None)})
for w in bpy.data.worlds:
 out['worlds'].append({'name':w.name,'nodes':w.use_nodes,'nodes_info':[{'type':n.bl_idname,'name':n.name,'inputs':{i.name: (list(i.default_value) if hasattr(i,'default_value') and hasattr(i.default_value,'__len__') else i.default_value) for i in n.inputs if hasattr(i,'default_value')} } for n in w.node_tree.nodes] if w.use_nodes and w.node_tree else []})
try: out['eevee_props']=[p.identifier for p in bpy.types.SceneEEVEE.bl_rna.properties]
except Exception as e: out['eevee_props']=str(e)
p=r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\inspection_R32_source_sync_20261126\R32_RENDER_API.json'
open(p,'w').write(json.dumps(out,indent=2)); print('saved',p,'scenes',len(out['scenes']),'materials',len(out['materials']),'lights',len(out['lights']))
