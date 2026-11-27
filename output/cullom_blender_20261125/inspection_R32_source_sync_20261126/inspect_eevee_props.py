import bpy,json
out={}
for sname in ['R31 | Kitchen interior','R31 | Cullom street clear exterior','R31 | Primary bathroom interior']:
 s=bpy.data.scenes[sname]; e=s.eevee
 vals={}
 for p in e.bl_rna.properties:
  try:
   v=getattr(e,p.identifier)
   if isinstance(v,(bool,int,float,str)): vals[p.identifier]=v
   elif p.identifier in ['ray_tracing_options']: vals[p.identifier]=str(v)
  except:pass
 out[sname]={'eevee':vals,'lights':[{'name':o.name,'type':o.data.type,'energy':o.data.energy,'loc':list(o.matrix_world.translation)} for o in s.objects if o.type=='LIGHT'],'objects':len(s.objects),'camera':s.camera.name if s.camera else None}
print(json.dumps(out,indent=2))
