import bpy, json, re
from pathlib import Path
from mathutils import Vector
src=Path(bpy.data.filepath).resolve(); out=src.parent/'R21_GEOMETRY_INSPECTION_R01.json'
phase1=bpy.data.scenes.get('01 | Phase1 Nov25 - R18 extended adjacent context')
if phase1 is None: raise RuntimeError('Phase 1 scene missing')
if bpy.context.window: bpy.context.window.scene=phase1
try: bpy.context.view_layer.update()
except: pass

def bbox(o):
    try:
        pts=[o.matrix_world @ Vector(v) for v in o.bound_box]
        return {'min':[round(min(p[i] for p in pts),4) for i in range(3)],'max':[round(max(p[i] for p in pts),4) for i in range(3)]}
    except: return None

def props(o):
    d={}
    for k in o.keys():
        if k=='_RNA_UI': continue
        try:
            v=o[k]
            if isinstance(v,(str,int,float,bool)): d[k]=v
            elif hasattr(v,'__iter__'): d[k]=list(v)
            else: d[k]=str(v)
        except: pass
    return d

terms=re.compile(r'parcel|lot|property|drive|apron|garage|fence|alley|curb|sidewalk|parkway|2300|site datum|grade|boundary|building footprint|roof|paver|canopy|tree|stair|window|door|wall|slab|floor|P1_',re.I)
collections=[]
for c in bpy.data.collections:
    parents=[p.name for p in bpy.data.collections if c.name in p.children.keys()]
    collections.append({'name':c.name,'direct_objects':len(c.objects),'children':[x.name for x in c.children],'parents':parents,'matched':bool(terms.search(c.name))})

scenes=[]
for s in bpy.data.scenes:
    scene={'name':s.name,'objects':len(s.objects),'camera':s.camera.name if s.camera else None,'resolution':[s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage],'engine':s.render.engine}
    if s.name.startswith('R20 |'):
        def excluded(layer,name):
            if layer.collection.name==name:return layer.exclude
            for ch in layer.children:
                z=excluded(ch,name)
                if z is not None:return z
            return None
        scene['garage_A_excluded']=excluded(s.view_layers[0].layer_collection,'PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED')
        scene['garage_B_excluded']=excluded(s.view_layers[0].layer_collection,'PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED')
    scenes.append(scene)

special=[]
for cname in ['PHASE 2 | Garage Option A - ONE CAR | NOT SELECTED','PHASE 2 | Garage Option B - TWO CAR DETACHED | NOT SELECTED']:
    c=bpy.data.collections.get(cname)
    if not c: special.append({'collection':cname,'missing':True}); continue
    objs=[]
    for o in c.objects:
        objs.append({'name':o.name,'type':o.type,'location':[round(x,4) for x in o.location],'dimensions':[round(x,4) for x in o.dimensions],'bounds':bbox(o),'props':props(o)})
    special.append({'collection':cname,'object_count':len(c.objects),'objects':objs})

matched=[]
for o in bpy.data.objects:
    cn=' | '.join(c.name for c in o.users_collection)
    if terms.search(o.name) or terms.search(cn):
        matched.append({'name':o.name,'type':o.type,'collections':[c.name for c in o.users_collection],'location':[round(x,4) for x in o.location],'dimensions':[round(x,4) for x in o.dimensions],'bounds':bbox(o),'props':props(o)})

root_children=[{'name':c.name,'objects':len(c.objects),'children':len(c.children)} for c in phase1.collection.children]
report={'file':str(src),'revision':'BL-R21','phase1_scene':phase1.name,'scene_count':len(scenes),'scenes':scenes,'collection_count':len(collections),'collections':collections,'phase1_root_collections':root_children,'garage_collections':special,'matched_object_count':len(matched),'matched_objects':matched}
out.write_text(json.dumps(report,indent=2,default=str),encoding='utf-8')
print(json.dumps({'output':str(out),'scenes':scenes,'collection_count':len(collections),'phase1_root_collections':root_children,'garage_A':special[0],'garage_B':special[1],'matched_object_count':len(matched)},indent=2,default=str)[:30000])
