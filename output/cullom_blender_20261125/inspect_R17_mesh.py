import bpy,json,pathlib
P=pathlib.Path(__file__).resolve().parent
S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R16-CTX-R04');C=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'))
out=[]
for i in [567374,567543,567166,567389,566782]:
 o=next(o for o in C.all_objects if o.get('source_id')==i)
 out.append({'id':i,'name':o.name,'materials':[m.name if m else None for m in o.data.materials],'polygons':len(o.data.polygons),'counts':{str(j):sum(p.material_index==j for p in o.data.polygons) for j in range(len(o.data.materials))}})
for o in C.all_objects:
 if o.name.startswith(('R15 | 2306','R15 | 2308','R15 | 2304')):out.append({'name':o.name,'materials':[m.name if m else None for m in o.data.materials],'polygons':len(o.data.polygons)})
(P/'delivery_CONTEXT_R05'/'mesh_material_inspection.json').write_text(json.dumps(out,indent=2))

