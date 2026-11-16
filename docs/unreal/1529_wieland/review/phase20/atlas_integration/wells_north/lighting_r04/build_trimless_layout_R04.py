"""Generate evidence-based R04 layout and actual 101.6 mm aperture GLB offline."""
from pathlib import Path
from collections import defaultdict,Counter
import json,math,hashlib
import numpy as np
import trimesh
from trimesh.visual.material import PBRMaterial
from scipy.ndimage import distance_transform_edt,label as cc_label

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
SNAP=ROOT/"review/phase20/atlas_integration/ue_snapshot_20261115.json"
PATHS=ROOT/"review/phase11/paths"
OUT=HERE/"trimless_4in_layout_R04.json"
GLB=HERE/"Trimless_4in_101p6mm_Aperture_R04.glb"
snap=json.loads(SNAP.read_text(encoding="utf-8"))
actors=snap["actors"]
fixtures=[a for a in actors if "Recessed_Can_Light" in a["label"] and a["class"]=="StaticMeshActor"]
emitters=[a for a in actors if "Recessed_Can_Light" in a["label"] and a["class"]=="PointLight"]
ceilings=[a for a in actors if a["label"].lower().startswith("ceilings_")]
maps={f:json.loads((PATHS/f"map_{f}.json").read_text(encoding="utf-8")) for f in ["L","1","2","3","4","R"]}
floor_z={"B":-152.4,"1":203.2,"2":528.3,"3":853.4,"4":1178.6,"R":1524.0}
floor_sort=["B","1","2","3","4","R"]
def level(a):
    return a["path"].split(".")[0]
def unit(a):
    s=level(a)
    for k in ("NorthTriplex","SouthTriplex","NorthPenthouse","SouthPenthouse"):
        if k in s: return k
    return "Unknown"
def floor_for_z(z):
    if z<340: return "B"
    if z<670: return "1"
    if z<1000: return "2"
    if z<1325: return "3"
    if z<1645: return "4"
    return "R"
def mirror_x(x,u):
    return x if "North" in u else -1508.0-x
def zone(y,f):
    if f=="B":
        return "basement_rec_cabinet_zone" if y>-1700 else ("basement_laundry_or_rear" if y<-2220 else "basement_stairs_corridor")
    return "front" if y>-1300 else ("rear" if y<-2200 else "center")
def map_data(x,y,u,f):
    m=maps["L" if f=="B" else f]
    xx=mirror_x(x,u)
    i=int((xx-m["x0"])/m["cell"])
    j=int((y-m["y0"])/m["cell"])
    if i<0 or j<0 or i>=m["nx"] or j>=m["ny"]:
        return {"map_status":"HOLD_OUT_OF_BOUNDS","wall_setback_cm":None,"mapped_cell":None}
    h=m["cells"][i][j][1]
    return {"map_status":"phase11_valid" if m["cells"][i][j][0]<0 else "HOLD_OBSTRUCTED_AT_EYE_HEIGHT",
            "mapped_cell":[i,j],"measured_floor_offset_cm":h}

def mesh(name,vertices,faces,colour,slot):
    v=np.asarray(vertices,dtype=np.float64)
    t=np.asarray(faces,dtype=np.int64)
    m=trimesh.Trimesh(vertices=v,faces=t,process=False)
    m.visual=trimesh.visual.TextureVisuals(material=PBRMaterial(
        name=f"{slot:02d}_{name}",baseColorFactor=colour,
        roughnessFactor=0.8 if slot==0 else (0.35 if slot==2 else 0.95),
        metallicFactor=0.0))
    return m
def band(r0,r1,z0,z1,n=96):
    verts=[]; faces=[]
    for z,r in ((z0,r0),(z0,r1),(z1,r0),(z1,r1)):
        for i in range(n):
            q=2*math.pi*i/n
            verts.append([r*math.cos(q),r*math.sin(q),z])
    for a,b in ((0,1),(2,3),(0,2),(1,3)):
        for i in range(n):
            j=(i+1)%n
            x=a*n+i;y=a*n+j;u=b*n+i;v=b*n+j
            faces.extend(((x,y,u),(y,v,u)))
    return verts,faces
def cone(inner0,inner1,z0,z1,n=96):
    verts=[];faces=[]
    for z,r in ((z0,inner0),(z1,inner1)):
        for i in range(n):
            q=2*math.pi*i/n
            verts.append([r*math.cos(q),r*math.sin(q),z])
    for i in range(n):
        j=(i+1)%n
        faces.extend(((i,j,n+i),(j,n+j,n+i)))
    return verts,faces
def disk(radius,z,n=96):
    verts=[[0,0,z]]
    verts.extend([[radius*math.cos(i*2*math.pi/n),radius*math.sin(i*2*math.pi/n),z] for i in range(n)])
    faces=[(0,i+1,(i+1)%n+1) for i in range(n)]
    return verts,faces
sc=trimesh.Scene()
# Opening at Z=0, 50.8mm radius = 4in clear aperture. Recess extends +Z
# into the ceiling. Exterior plaster transition is only 1.8mm wide.
for idx,(nm,shape,color) in enumerate([
    ("Plaster_flush_transition_4in",band(.0508,.0526,0,.00065),[242,241,236,255]),
    ("Dark_deep_conical_baffle",cone(.0508,.0405,.00055,.0300),[18,18,18,255]),
    ("Warm_diffuser",disk(.0385,.031),[235,209,168,255]),
]):
    sc.add_geometry(mesh(nm,*shape,color,idx),geom_name=nm,node_name=nm)
sc.export(GLB)
records=[]
holds=[]
bylevel=defaultdict(list)
for a in fixtures:
    u=unit(a)
    x,y,z=[float(v) for v in a["loc"]]
    matches=sorted((b for b in emitters
         if unit(b)==u and abs(b["loc"][0]-x)<2.0 and abs(b["loc"][1]-y)<2.0
         and 175< b["loc"][2]-z <270),
         key=lambda b:b["loc"][2],reverse=True)
    if len(matches)!=2:
        holds.append({"source":a["path"],"reason":"source_can_does_not_have_two_verified_emitter_matches","matches":len(matches)})
        continue
    top_z=float(matches[0]["loc"][2])
    f=floor_for_z(top_z)
    m=map_data(x,y,u,f)
    ceil=sorted((c for c in ceilings if unit(c)==u and abs(c["loc"][2]-top_z)<145),
                key=lambda c:math.hypot(c["loc"][0]-x,c["loc"][1]-y))
    closest=ceil[0] if ceil else None
    dist=math.hypot(closest["loc"][0]-x,closest["loc"][1]-y) if closest else None
    # Original Revit fixture and exactly two saved sources determine XY / Z.
    # Ceiling actor origin is a *hint*, never a room polygon or exact face.
    status="READY_SOURCE_RETROFIT"
    if f=="R" and not closest: status="HOLD_ROOF_COVER_NOT_VERIFIED"
    rec={
        "id":f"TRIMLESS_R04_{u}_{f}_{len(records)+1:03d}",
        "unit":u,"floor":f,"zone":zone(y,f),
        "status":status,
        "location_cm":[round(x,3),round(y,3),round(top_z,3)],
        "source_fixture_actor":a["path"],
        "source_fixture_label":a["label"],
        "source_fixture_mesh":a["components"][0]["mesh"] if a["components"] else None,
        "existing_emitter_actors":[b["path"] for b in matches],
        "existing_emitter_z_cm":[round(b["loc"][2],3) for b in matches],
        "ceiling_actor_hint":closest["path"] if closest else None,
        "ceiling_origin_distance_xy_cm":round(dist,2) if dist is not None else None,
        "ceiling_actor_is_not_face_measurement":True,
        "room_map":m,
        "photometry":{"action":"RETAIN_EXISTING_TWO_POINTLIGHTS","new_light_count":0,
                      "target_nominal":"3000K, 600-800 lm per 4in recessed fixture if later photometric redesign authorized"},
        "geometry":{"clear_aperture_diameter_mm":101.6,"trim":"flush_plaster_zero_bezel",
                    "conical_recess_depth_mm":30,"asset_glb":GLB.name}
    }
    records.append(rec)
    bylevel[(u,f)].append(rec)
for rec in records:
    same=bylevel[(rec["unit"],rec["floor"])]
    ds=sorted(math.dist(rec["location_cm"][:2],q["location_cm"][:2]) for q in same if q["id"]!=rec["id"])
    rec["nearest_existing_same_unit_floor_cm"]=round(ds[0],1) if ds else None
    rec["nominal_spacing_target_cm"]=[121.92,182.88]
    if ds and ds[0]<80:
        rec["spacing_note"]="Existing close-set or accent pair retained; no automatic redistribution"
    elif ds and ds[0]>260:
        rec["spacing_note"]="Potential source coverage gap; room boundaries and ceiling contact need targeted verification"
    else:
        rec["spacing_note"]="Existing source placement retained"
groups=[{"unit":u,"floor":f,"existing_retrofits":len(v),
         "ready":sum(r["status"]=="READY_SOURCE_RETROFIT" for r in v),
         "held":sum(r["status"]!="READY_SOURCE_RETROFIT" for r in v)}
        for (u,f),v in sorted(bylevel.items(),key=lambda k:(k[0][0],floor_sort.index(k[0][1])))]
manifest={
    "schema":"shb.trimless_4in.R04","source_snapshot":str(SNAP),
    "source_snapshot_sha256":hashlib.sha256(SNAP.read_bytes()).hexdigest(),
    "source_floor_maps":str(PATHS/"map_{L,1,2,3,4,R}.json"),
    "coordinate_system":"UE world cm, north -X, east -Y, up +Z",
    "mirroring_rule":"South horizontal coordinate maps to north survey via x_north=-1508-x_south; source fixtures are scheduled independently in each original unit",
    "aperture_mm":101.6,"nominal_spacing_ft":[4,6],
    "mode":"SOURCE-PRESERVING RETROFIT; no new photometric lights or arbitrary room additions",
    "source_existing_can_mesh_count":len(fixtures),
    "source_existing_can_pointlight_count":len(emitters),
    "two_existing_lights_per_fixture":True,
    "aperture_mesh_glb":str(GLB),
    "roof_policy":"Only existing source placements with nearby roof ceiling records proceed; do not add cans to exposed terraces",
    "gap_policy":"Unidentified rooms, soffits, and cabinetry alignment held for ceiling-face/room-poly verification before adding fixtures",
    "groups":groups,
    "holds":holds,
    "placements":records
}
OUT.write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"placements":len(records),"holds":len(holds),"groups":groups,
                  "roof_held":sum(r["status"]!="READY_SOURCE_RETROFIT" for r in records),
                  "aperture_glb_bytes":GLB.stat().st_size,"output":str(OUT)},indent=2))
