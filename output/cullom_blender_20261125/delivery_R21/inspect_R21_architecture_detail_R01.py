import bpy,json
from pathlib import Path
from mathutils import Vector
src=Path(bpy.data.filepath).resolve(); out=src.parent/'R21_ARCHITECTURE_DETAIL_R01.json'
phase1=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']

def world_matrix(o):
    if o.parent:
        return world_matrix(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis
    return o.matrix_basis

def bounds(o):
    m=world_matrix(o)
    pts=[m @ Vector(v) for v in o.bound_box]
    return {'min':[round(min(p[i] for p in pts),4) for i in range(3)],'max':[round(max(p[i] for p in pts),4) for i in range(3)]}

def pprops(o):
    d={}
    for k in o.keys():
        if k=='_RNA_UI': continue
        try:
            v=o[k]
            if isinstance(v,(str,int,float,bool)): d[k]=v
            elif hasattr(v,'__iter__'): d[k]=list(v)
        except: pass
    return d

roots=['01 | Lower level -5ft2in','02 | First floor +5ft4in','03 | Second floor +15ft10in','04 | Roof +27ft3.25in','05 | Helix and vertical circulation','06 | Site datum and visualization context','09 | Coordination markers - no construction geometry','10 | Neighborhood context CTX-R01 - GIS and interpreted detail']
result=[]
for rn in roots:
    c=bpy.data.collections.get(rn)
    if not c: continue
    item={'root':rn,'children':[],'object_count':len(c.all_objects)}
    for cc in c.children:
        ci={'name':cc.name,'object_count':len(cc.all_objects),'objects':[]}
        for o in cc.all_objects:
            ci['objects'].append({'name':o.name,'type':o.type,'dimensions':[round(x,4) for x in o.dimensions],'location':[round(x,4) for x in o.location],'rotation':[round(x,4) for x in o.rotation_euler],'bounds':bounds(o),'props':pprops(o)})
        item['children'].append(ci)
    # include direct root objects
    item['direct_objects']=[{'name':o.name,'type':o.type,'dimensions':[round(x,4) for x in o.dimensions],'location':[round(x,4) for x in o.location],'bounds':bounds(o),'props':pprops(o)} for o in c.objects]
    result.append(item)
# garage option footprint geometry, computed with matrix_basis to fix stale matrix_world in background mode
for rn in ['PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED','PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED']:
    c=bpy.data.collections[rn]
    result.append({'root':rn,'object_count':len(c.objects),'objects':[{'name':o.name,'location':[round(x,4) for x in o.location],'dimensions':[round(x,4) for x in o.dimensions],'rotation':[round(x,4) for x in o.rotation_euler],'bounds':bounds(o),'props':pprops(o)} for o in c.objects]})
report={'file':str(src),'phase1_scene':phase1.name,'roots':result}
out.write_text(json.dumps(report,indent=2,default=str),encoding='utf-8')
summary=[]
for x in result:
    if 'children' in x: summary.append({'root':x['root'],'object_count':x['object_count'],'children':[{ 'name':c['name'],'object_count':c['object_count']} for c in x['children']]})
    else:
        slabs=[o for o in x['objects'] if 'floor slab' in o['name']]
        summary.append({'root':x['root'],'object_count':x['object_count'],'slabs':slabs})
print(json.dumps({'output':str(out),'summary':summary},indent=2,default=str)[:25000])
