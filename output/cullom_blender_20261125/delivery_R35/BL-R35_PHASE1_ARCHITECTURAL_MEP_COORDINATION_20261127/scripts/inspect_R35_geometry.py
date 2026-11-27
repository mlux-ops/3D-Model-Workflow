import bpy, json, os, re
from mathutils import Vector

out=os.path.join(os.path.dirname(bpy.data.filepath),'reports','R35_TARGET_GEOMETRY_R01.json')
terms=re.compile(r'(?i)(doghouse|roof enclosure|H3|H5|18R|18th|tread 1[6-8]|riser 1[6-8]|landing|W206|W203|W207|W104|W108|W113|CH-1|DV-1|DV-2|boiler|water heater|B-1|WH-1|scupper|collector|downspout|parapet|powder.*wall|powder.*door|W2|west lot-line)')

def bounds(o):
    pts=[o.matrix_world @ Vector(c) for c in o.bound_box]
    return [[round(min(p[i] for p in pts),5),round(max(p[i] for p in pts),5)] for i in range(3)]

def props(o):
    d={}
    for k in o.keys():
        if k=='_RNA_UI': continue
        try:
            v=o[k]
            d[k]=v if isinstance(v,(str,int,float,bool)) or v is None else str(v)
        except Exception: d[k]='<unreadable>'
    return d

scenes=[]
for s in bpy.data.scenes:
    if not re.search(r'(?i)(Phase1 Nov25|R33|R34)',s.name): continue
    hits=[]
    for o in s.objects:
        if terms.search(o.name) or any(terms.search(c.name) for c in o.users_collection):
            hits.append({'name':o.name,'type':o.type,'bounds':bounds(o),'dimensions':[round(float(v),5) for v in o.dimensions], 'location':[round(float(v),5) for v in o.matrix_world.translation], 'collections':sorted(c.name for c in o.users_collection),'props':props(o)})
    scenes.append({'scene':s.name,'objects':len(s.objects),'camera':s.camera.name if s.camera else None,'matches':hits})

with open(out,'w',encoding='utf-8') as f: json.dump({'blend':bpy.data.filepath,'scenes':scenes},f,indent=2)
print('WROTE',out)
for s in scenes:
    if re.search(r'Phase1 Nov25|R33 \| Source|R33 \| Upper stair',s['scene']):
        print('\nSCENE',s['scene'],'objects',s['objects'],'camera',s['camera'])
        for o in s['matches']:
            if re.search(r'(?i)(doghouse|roof enclosure|18R|18th|tread 1[6-8]|riser 1[6-8]|landing|CH-1|DV-1|DV-2|W206|W203|W207|W104|W108|W113|scupper|collector|downspout|parapet)',o['name']):
                print('OBJ',o['name'],'bounds',o['bounds'],'dims',o['dimensions'],'coll',o['collections'],'props',o['props'])
