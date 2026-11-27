"""Inspect saved native JSON for Bath4 contact/plane evidence; no Blender work."""
from pathlib import Path
from collections import defaultdict
import json
here=Path(__file__).resolve().parent
source=here.parent/"visualization"/"evidence"/"r01"
baseline=json.loads((source/"South-native-baseline.json").read_text(encoding="utf-8"))
subset=json.loads((here/"evidence"/"bath4_room_probe_subset.json").read_text(encoding="utf-8"))
room=subset["room"]
objects=baseline["objectStates"]
extended=baseline["extendedObjects"]
named=[]
for name,state in objects.items():
    p=state.get("properties",{})
    if name.startswith("South Bath 4 |") or "Bath 4" in str(p.get("Selection room","")):
        ext=extended.get(name,{})
        named.append({"name":name,"state":{k:v for k,v in state.items() if k in ("parent","type","data","matrix","materials","properties")},"extended":ext})
(here/"evidence"/"bath4_native_objects.json").write_text(json.dumps({"source_date":baseline.get("dateUtc"),"source_sha256":baseline["summary"]["sourceSha256"],"objects":named},indent=2),encoding="utf-8")
planes=[]
for surface in room["surfaces"]:
    if surface["object"] not in ("IFC | IfcWallStandardCase | 16428805","IFC | IfcWallStandardCase | 16428814","IFC | IfcWallStandardCase | 16428619"): continue
    grouped=defaultdict(list)
    for poly in surface.get("polygons",[]):
        n=poly.get("worldNormal",[0,0,0])
        verts=poly.get("worldVertices",[])
        if not verts: continue
        axis=max(range(3),key=lambda i:abs(n[i]))
        if abs(n[axis])<0.99: continue
        plane=sum(v[axis] for v in verts)/len(verts)
        key=(axis,round(n[axis],4),round(plane,6))
        grouped[key].append(poly)
    for key,polys in grouped.items():
        allv=[v for p in polys for v in p["worldVertices"]]
        bound=[[min(v[i] for v in allv),max(v[i] for v in allv)] for i in range(3)]
        planes.append({"object":surface["object"],"axis":"XYZ"[key[0]],"normal_sign":key[1],"plane_m":key[2],"bounds_m":bound,"polygon_indices":[p["index"] for p in polys]})
out={"qualification":room.get("qualification"),"fresh_static_objects":room.get("freshNamedStaticObjects"),"wall_planes":planes,"selected_object_count":len(named),"selected_names":[n["name"] for n in named],"extended_sample":named[0]["extended"] if named else None}
(here/"evidence"/"bath4_contact_schema.json").write_text(json.dumps(out,indent=2),encoding="utf-8")
print(json.dumps(out,indent=2))

