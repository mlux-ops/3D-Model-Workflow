"""Derive bounded North bath source-face evidence from the integrator's read-only JSON."""
from pathlib import Path
import hashlib
import json
from collections import defaultdict

ROOT=Path(__file__).resolve().parent
VIZ=ROOT.parent/"visualization"
TARGET_PATH=VIZ/"evidence"/"r01"/"finish-scope-targets.json"
PROBE_PATH=VIZ/"evidence"/"r01"/"North-room-face-probe.json"
targets=json.loads(TARGET_PATH.read_text(encoding="utf-8"))
probe=json.loads(PROBE_PATH.read_text(encoding="utf-8"))
selected=[t for t in targets["targets"] if t["unit"]=="North" and t["room"] in ("Bath 2","Bath 3")]
source_records=[]
rooms=[]
for room in probe["rooms"]:
    if room["name"] not in ("Bath 2","Bath 3"):
        continue
    surface_summary=[]
    selected_faces=[]
    for surface in room["surfaces"]:
        groups=defaultdict(list)
        for poly in surface["polygons"]:
            material=poly.get("material","")
            if room["name"]=="Bath 3" and "Tones Emerald" in material:
                normal=poly["worldNormal"]
                axis=max(range(3),key=lambda n:abs(normal[n]))
                if abs(normal[axis])>0.99999:
                    values=[v[axis] for v in poly["worldVertices"]]
                    if max(values)-min(values)<1e-6:
                        key=(material,axis,1 if normal[axis]>0 else -1,round(sum(values)/len(values),8))
                        groups[key].append(poly)
            if room["name"]=="Bath 2" and surface["object"].endswith("15501471"):
                selected_faces.append(poly)
        if groups:
            for (material,axis,sign,coordinate),polys in groups.items():
                verts=[v for p in polys for v in p["worldVertices"]]
                bounds=[[min(v[n] for v in verts),max(v[n] for v in verts)] for n in range(3)]
                source_records.append({"room":room["name"],"object":surface["object"],"material":material,"axis":"XYZ"[axis],"normalSign":sign,"planeMetres":coordinate,"boundsMetres":bounds,"polygonIndices":[p["index"] for p in polys],"polygons":polys})
        mats=sorted(set(p.get("material","") for p in surface["polygons"]))
        surface_summary.append({"object":surface["object"],"boundsMetres":surface["worldBounds"],"polygons":len(surface["polygons"]),"materials":mats})
    extra={k:v for k,v in room.items() if k not in ("surfaces","sightlines","cameraSightlines") and not isinstance(v,(list,dict))}
    rooms.append({"room":room["name"],"sourceKeys":list(room),"metadata":extra,"surfaces":surface_summary,"partialWallSourceFaces":selected_faces})
result={
    "revision":"R03A","status":"read-only measured-face supplement; no accepted finish area or model mutation",
    "sources":[{"path":str(p),"sha256":hashlib.sha256(p.read_bytes()).hexdigest()} for p in (TARGET_PATH,PROBE_PATH)],
    "sourceBlendSha256":probe["sourceSha256"],"targets":selected,"niche":targets["northBath2Niche"],
    "northBath3TilePlanes":source_records,"rooms":rooms,
}
out=ROOT/"evidence"/"R03A_SOURCE_FACES.json"
out.write_text(json.dumps(result,indent=2),encoding="utf-8")
summary={"file":out.name,"targets":len(selected),"n3_tile_planes":[{k:v for k,v in row.items() if k!="polygons"} for row in source_records],"rooms":[{"room":r["room"],"sourceKeys":r["sourceKeys"],"surfaceCount":len(r["surfaces"]),"partialWallPolygonCount":len(r["partialWallSourceFaces"])} for r in rooms],"niche":result["niche"]}
print(json.dumps(summary))
