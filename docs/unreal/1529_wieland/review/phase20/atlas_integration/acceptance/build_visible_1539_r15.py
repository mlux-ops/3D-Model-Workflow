"""Copied entire live R15 opaque grid cell, with added 1539 stone cornice relief.
No Unreal calls, no other native asset changes. Transform stays R15 cell actor's.
"""
import json
from pathlib import Path
import numpy as np
import trimesh
from trimesh.visual.material import PBRMaterial

BASE=Path(__file__).resolve().parents[4]/"review/phase7/fit"
OUT=Path(__file__).resolve().parent
NAME="R15_PART_opaque_xm05_yp03_part01"
data=np.load(BASE/"raw"/(NAME+".npz"))
fit=np.load(BASE/"plan"/(NAME+".npz"))
vert=np.array(data["positions"],dtype=float)
vert[:,2]+=fit["lift"]
faces=np.asarray(data["triangles"],dtype=int)
mids=np.asarray(data["material_ids"],dtype=int)
keep=np.ones(len(faces),dtype=bool)
keep[fit["remove"]]=False
assert len(vert)==22763 and len(faces)==11401 and len(data["slot_names"])==30

scene=trimesh.Scene()
colors={"limestone":[175,166,148,255],
        "wells_stone":[153,142,126,255],
        "wells_stone_light":[211,201,183,255],
        "metal":[49,48,46,255],
        "roof":[76,73,70,255],
        "brick_red":[153,88,68,255]}

def box_at_world(world_bounds):
    """R15 actor origin is [15482.32,5053.7,0] cm; output local metres."""
    x0,x1,y0,y1,z0,z1=world_bounds
    x0=(x0-15482.32)/100;x1=(x1-15482.32)/100
    y0=(y0-5053.7)/100;y1=(y1-5053.7)/100
    z0/=100;z1/=100
    geom=trimesh.creation.box(extents=[x1-x0,y1-y0,z1-z0])
    geom.apply_translation([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2])
    return geom

# The existing modeled 1539 greystone, metal/glass/entry and existing neighboring
# grid faces are retained byte-for-byte in face order and coordinates (apart
# from the previously documented fitted per-vertex ground lift).
# Add ONLY shallow trim pieces to historic front on photographed west/Wells face.
# Material IDs 9/10 are source 1539 stone and lighter stone; no new slots.
adds={i:[] for i in range(len(data["slot_names"]))}
# Front existing 1539 west wall located around world y=-8902cm,
# x -1772..-1057cm; avoid extending to neighboring 1535/1541 footprints.
# A shallow belt/cornice and evenly spaced carved dentils at the bay spring line.
adds[10].append(box_at_world((-1748,-1085,-8893,-8879,1125,1146)))
adds[9].append(box_at_world((-1752,-1080,-8897,-8878,1146,1173)))
for x in np.linspace(-1721,-1110,17):
    adds[10].append(box_at_world((x-7,x+7,-8894,-8875,1095,1127)))
# Two paired stone bay-side stringcourse/sill returns, avoiding existing openings.
adds[10].append(box_at_world((-1730,-1584,-8893,-8875,840,855)))
adds[10].append(box_at_world((-1295,-1113,-8893,-8875,840,855)))

def mat_for(i):
    name=str(data["slot_names"][i])
    c=next((value for key,value in colors.items() if key in name.lower()),[155,152,148,255])
    return PBRMaterial(name=f"{i:02d}_{name}",baseColorFactor=np.asarray(c,dtype=np.uint8),
                       metallicFactor=0.0,roughnessFactor=0.89)

for i,name in enumerate(data["slot_names"]):
    selected=faces[keep&(mids==i)]
    if len(selected):
        mesh=trimesh.Trimesh(vertices=vert/100,faces=selected,process=False)
    else:
        mesh=trimesh.Trimesh(vertices=np.zeros((0,3)),faces=np.zeros((0,3),dtype=int),process=False)
    if adds[i]:
        mesh=trimesh.util.concatenate([mesh,*adds[i]])
    mesh.visual=trimesh.visual.TextureVisuals(material=mat_for(i))
    scene.add_geometry(mesh,geom_name=f"{i:02d}_{name}",node_name=f"{i:02d}_{name}")

dst=OUT/"1539_N_Wells_R15_xm05_yp03_opaque_Replacement.glb"
dst.write_bytes(scene.export(file_type="glb"))
rec={
  "file":str(dst),
  "replaces_actor":"R15_PART_opaque_xm05_yp03_part01",
  "actor_path":"/Game/Wieland1529/Surroundings/L_Surroundings_R15.L_Surroundings_R15:PersistentLevel.StaticMeshActor_18",
  "mesh_original":"/Game/Wieland1529/Surroundings/R15Fit/SM_R15fit_opaque_xm05_yp03_part01.SM_R15fit_opaque_xm05_yp03_part01",
  "actor_loc_cm":[15482.32,5053.7,0],
  "rotation":[0,0,0],"scale":[1,1,1],
  "input_raw":str(BASE/"raw"/(NAME+".npz")),
  "input_fitted_plan":str(BASE/"plan"/(NAME+".npz")),
  "unmodified_native_triangle_count":int(keep.sum()),
  "added_1539_only_triangles":int(sum(len(m.faces) for group in adds.values() for m in group)),
  "material_slots":list(map(str,data["slot_names"])),
  "slot_count":len(data["slot_names"]),
  "source_1539_slots":[7,8,9,10,11,12],
  "other_grid_cell_source_faces_preserved":True,
  "glass_actor_untouched":"R15_PART_glass_xm05_yp03_part01",
  "rear_2026_proposal_untouched":True,
  "intended_import":"Swap opaque grid actor mesh only; preserve its existing location/rotation/scale and override all 30 materials to original actor overrides; do not spawn second coincident grid actor.",
  "photo_source":"Historic four-storey street photo YIMBY 2025-07-25 publication; no image texture"
}
(OUT/"1539_N_Wells_R15_replacement_receipt.json").write_text(json.dumps(rec,indent=2),encoding="utf-8")
print(json.dumps({"file":str(dst),"size_bytes":dst.stat().st_size,
                  "source_faces":rec["unmodified_native_triangle_count"],
                  "added_faces":rec["added_1539_only_triangles"],
                  "actor":rec["replaces_actor"],"slots":rec["slot_count"]},indent=2))
