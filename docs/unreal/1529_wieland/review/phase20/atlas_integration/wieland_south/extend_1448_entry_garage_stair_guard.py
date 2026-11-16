"""Add photo-observed physical 1448 garage, stoop, cheek walls and iron guards.

This script builds a replacement GLB and a standalone attachment GLB, both in
source-local metres, plus native-centimetre geometry. It only writes in this
worker's directory and never invokes Unreal or touches source meshes.

Architectural presence is photo-supported; all working dimensions here remain
design-preview inferences until a site/elevation measurement is available.
"""
import json
import math
from pathlib import Path
from copy import deepcopy

import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
BASE_FILE = HERE / "NDF_785705_ThreeArch_REVIEW.json"
ORIGINAL = json.loads(BASE_FILE.read_text(encoding="utf-8"))
GROUPS = json.loads((HERE / "group_face_ranges_1448.json").read_text(encoding="utf-8"))
FULL_JSON = HERE / "NDF_785705_ThreeArch_EntryGarageR02.json"
FULL_GLB = HERE / "NDF_785705_ThreeArch_EntryGarageR02.glb"
ADDON_GLB = HERE / "NDF_785705_EntryGarageStairGuard_ADDON.glb"

# The first 1448 candidate already imported by prime has its garage + entry
# openings at these offsets. Build directly into those existing voids.
ARCH = ORIGINAL["arch_geometry_assumptions"]
gar_u0, gar_u1 = ARCH["garage_x_offset_cm_from_left_inferred"]
entry_u0, entry_u1 = ARCH["entry_x_offset_cm_from_left_inferred"]
g = GROUPS["groups"][1]
outward = np.asarray(g["normal_outward_xy"], dtype=float)
inward = -outward
t = np.array([-inward[1], inward[0]], dtype=float)
ref = np.asarray(g["world_xy"], dtype=float)
wall_plane_d = float(np.dot(inward, ref))
first_center = ORIGINAL["arch_actual_geometries"][0]["center_u_cm_inferred"]
left_u = first_center - ARCH["arch_center_offset_cm_from_left"][0]
assert len(ORIGINAL["material_slots"]) == 6

def P(u, depth, z):
    xy = inward * (wall_plane_d + depth) + t * u
    return np.array([xy[0], xy[1], z], dtype=float)

addition_v = []
addition_t = []
addition_m = []
addition_uv = []
feature_stats = {}

def add_triangle(p0, p1, p2, slot):
    tri = np.array([p0, p1, p2], dtype=float)
    norm = np.cross(tri[1]-tri[0], tri[2]-tri[0])
    if np.linalg.norm(norm) < 1e-7:
        return
    dominant = int(np.argmax(abs(norm)))
    aa, bb = ((1,2) if dominant==0 else ((0,2) if dominant==1 else (0,1)))
    start = len(addition_v)
    addition_v.extend(tri.tolist())
    addition_t.append([start, start+1, start+2])
    addition_m.append(int(slot))
    addition_uv.extend([[float(x[aa])/100.0, float(x[bb])/100.0] for x in tri])

def add_quad(points, slot, toward):
    ps = [np.asarray(x,dtype=float) for x in points]
    toward=np.asarray(toward,dtype=float)
    if toward.shape==(2,):
        toward=np.array([toward[0],toward[1],0.0])
    if np.dot(np.cross(ps[1]-ps[0],ps[2]-ps[0]), toward) < 0:
        ps = [ps[0], ps[3], ps[2], ps[1]]
    add_triangle(ps[0],ps[1],ps[2],slot)
    add_triangle(ps[0],ps[2],ps[3],slot)

def box(u0,u1,d0,d1,z0,z1,slot, label):
    assert u1>u0 and d1>d0 and z1>z0
    c = [P(u,d,z) for u,d,z in (
        (u0,d0,z0),(u1,d0,z0),(u1,d1,z0),(u0,d1,z0),
        (u0,d0,z1),(u1,d0,z1),(u1,d1,z1),(u0,d1,z1))]
    faces = (
        ((0,3,2,1),[0,0,-1]), ((4,5,6,7),[0,0,1]),
        ((0,1,5,4),-inward), ((3,7,6,2),inward),
        ((0,4,7,3),-t), ((1,2,6,5),t),
    )
    for face,direction in faces:
        add_quad([c[i] for i in face],slot,direction)
    feature_stats[label] = feature_stats.get(label,0) + 1

def beam(start,end,width,slot,label):
    """Square-section 3D prism between two actual local-space XYZ endpoints."""
    a,b=np.asarray(start,float),np.asarray(end,float)
    axis=b-a
    length=np.linalg.norm(axis)
    if length <= 1e-5:
        return
    axis/=length
    reference=np.array([0.,0.,1.]) if abs(axis[2])<.93 else np.array([1.,0.,0.])
    side=np.cross(axis,reference)
    side/=np.linalg.norm(side)
    rise=np.cross(side,axis)
    hw=width*.5
    c = [center+side*s*hw+rise*r*hw
         for center in (a,b)
         for s,r in ((-1,-1),(1,-1),(1,1),(-1,1))]
    parts = (
        ((0,1,2,3),-axis),((4,7,6,5),axis),
        ((0,4,5,1),-rise),((3,2,6,7),rise),
        ((0,3,7,4),-side),((1,5,6,2),side),
    )
    for face,target in parts:
        add_quad([c[i] for i in face],slot,target)
    feature_stats[label] = feature_stats.get(label,0) + 1

gu0 = left_u + gar_u0
gu1 = left_u + gar_u1
eu0 = left_u + entry_u0
eu1 = left_u + entry_u1

# Five horizontal garage relief courses and four vertical face divisions.
# Source photograph shows a distinct lower panel garage; panel dimensions
# and exact finish are preview assumptions, fitted to the pre-existing void.
gz0,gz1 = ARCH["garage_local_z_cm_inferred"]
box(gu0+4,gu1-4,13.0,15.5,gz0+5,gz1-5,2,"metal_garage_panel_body")
for z in np.linspace(gz0+7,gz1-7,6):
    box(gu0+5,gu1-5,10.5,13.0,z-1.5,z+1.5,4,"garage_horizontal_reveal")
for u in np.linspace(gu0+5,gu1-5,5):
    box(u-1.6,u+1.6,10.5,13.0,gz0+7,gz1-7,4,"garage_panel_mullion")

# Actual visible stone jambs and lintel physically stand out from the face.
# They sit only on intact wall alongside the existing garage void.
box(gu0-14,gu0-2,-5,0,gz0-5,gz1+12,5,"limestone_garage_jamb")
box(gu1+2,gu1+14,-5,0,gz0-5,gz1+12,5,"limestone_garage_jamb")
box(gu0-14,gu1+14,-5,0,gz1+3,gz1+17,5,"limestone_garage_lintel")

# Door slab in existing right-side candidate doorway opening, offset in front
# of prior planar glazing. Add three inset vertical stiles + door handle.
ez0,ez1 = ARCH["entry_local_z_cm_inferred"]
box(eu0+2,eu1-2,12.5,16.0,ez0+2,ez1-2,2,"recessed_entry_door_slab")
for u in (eu0+7,eu1-7):
    box(u-1.3,u+1.3,10.4,12.5,ez0+18,ez1-12,4,"entry_door_panel_stile")
box(eu0+9,eu1-9,10.4,12.5,ez0+90,ez0+96,4,"entry_door_crossbar")
beam(P(eu1-8,7,ez0+113),P(eu1-8,1,ez0+113),2.8,4,"entry_door_pull")

# Stone threshold and four clearly modeled exterior treads. Each tread is a
# volumetric box whose upper surface descends toward the street; supporting
# cheek walls are continuous independent solids on both stair edges.
su0=eu0-14
su1=eu1+6
landing_z=ez0
step_count=5
step_run=26.0
step_rise=19.5
for i in range(step_count):
    out_d0=-2.0-(i+1)*step_run
    out_d1=-2.0-i*step_run
    top=landing_z-i*step_rise
    box(su0,su1,out_d0,out_d1,-100.0,top,5,"solid_stone_stair_tread")
    # Photo shows stone edge nosings; each cap is separate real relief.
    box(su0,su1,out_d0,out_d0+5.0,top-2.5,top+1.0,5,"stone_stair_nosing")

def cheek_wall(u0,u1,label):
    """Tapered raised stone side wall, with downhill top following stair."""
    d_lo=-2.0-step_count*step_run-5
    d_hi=-2.0
    z_lo=40.0
    z_hi=landing_z+34.0
    polygon=[(d_lo,-100),(d_hi,-100),(d_hi,z_hi),(d_lo,z_lo)]
    on0=[P(u0,d,z) for d,z in polygon]
    on1=[P(u1,d,z) for d,z in polygon]
    add_quad(on0,5,-t)
    add_quad(on1,5,t)
    for j in range(4):
        nextj=(j+1)%4
        pa,pb=on0[j],on0[nextj]
        pc,pd=on1[nextj],on1[j]
        normal=np.cross(pb-pa,pc-pa)
        add_quad([pa,pb,pc,pd],5,normal)
    feature_stats[label]=feature_stats.get(label,0)+1
    return (d_lo,d_hi,z_lo,z_hi)

left_cheek=(su0-12.5,su0-.5)
right_cheek=(su1+.5,su1+12.5)
left_profile=cheek_wall(*left_cheek,"raised_limestone_stair_cheek")
right_profile=cheek_wall(*right_cheek,"raised_limestone_stair_cheek")

# Steel posts, sloping upper guard and parallel lower rail. Six pickets/side.
for ulo, uhi in (left_cheek,right_cheek):
    center=(ulo+uhi)/2
    posts=[]
    for depth in np.linspace(-131.0,-7.0,6):
        frac=(depth+137.0)/135.0
        stone_top=40.0+(landing_z+34.0-40.0)*frac
        btm=P(center,depth,stone_top+3.0)
        top=P(center,depth,stone_top+76.0)
        beam(btm,top,2.5,2,"stair_iron_guard_picket")
        posts.append((depth,stone_top))
    for rail_h in (20.0,75.0):
        d0,z0=posts[0]
        d1,z1=posts[-1]
        beam(P(center,d0,z0+rail_h),
             P(center,d1,z1+rail_h),2.5,2,
             "sloping_iron_stair_guard_rail")

# Two independent low iron fence portions on solid frontage; garage drive and
# stair passage remain open. These are a photo-supported iron fence motif.
for lo,hi in ((left_u+5,left_u+55),(left_u+398,left_u+485)):
    d=-26.0
    for u in np.linspace(lo+6,hi-6,max(3,int((hi-lo)/15))):
        beam(P(u,d,5),P(u,d,103),2.3,2,"courtyard_fence_picket")
    for z in (23.0,96.0):
        beam(P(lo,d,z),P(hi,d,z),2.7,2,"courtyard_fence_horiz_rail")
    for u in (lo,hi):
        beam(P(u,d,0),P(u,d,109),4.2,2,"courtyard_fence_post")

# Two true horizontal cut-stone courses on the brick portion, avoiding source
# arches and upper source window bands. Their projective depths are inferred.
box(left_u+6,left_u+598,-3.5,0,443.0,453.0,5,"continuous_stone_belt")
box(left_u+6,left_u+598,-3.5,0,819.0,829.0,5,"continuous_stone_belt")

old_v = len(ORIGINAL["vertices"])
old_t = len(ORIGINAL["triangles"])
result = deepcopy(ORIGINAL)
result["name"]="NDF_785705_ThreeArch_EntryGarageR02"
result["status"]="REVIEW_ONLY_PHOTO_BACKED_FEATURES_WITH_INFERRED_DIMENSIONS"
result["vertices"].extend(addition_v)
result["triangles"].extend([[i+old_v for i in face] for face in addition_t])
result["tri_mat"].extend(addition_m)
result["uv0_m"].extend(addition_uv)
result["physical_details"]={
    "source_observed":["lower panel garage","raised recessed entry",
        "stone entrance stair/cheek wall","iron fence and stair rail",
        "pale horizontal stone belts"],
    "inferred_not_surveyed":["garage panel grid and finish",
        "door leaf subdivision","five stair treads with 19.5cm nominal rise",
        "stone cheek height","rail post quantities and height",
        "courtyard fence spacing and band elevations",
        "original candidate opening location; camera/right orientation pending"],
    "new_geometry_elements":feature_stats,
    "new_triangles":len(addition_t),
    "source_original_triangle_count":old_t,
    "unchanged_pivot_cm":ORIGINAL["pivot"],
    "source_actor_to_replace":"/Game/Wieland1529/Surroundings/L_Nearby_Detail.L_Nearby_Detail:PersistentLevel.StaticMeshActor_1364",
    "units":"cm",
}
FULL_JSON.write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")

palette=[
    (0.55,0.24,0.18,1.0), # red brick
    (0.25,0.26,0.28,1.0), # roof
    (0.11,0.13,0.16,1.0), # metal rail/garage
    (0.12,0.21,0.30,0.86), # glass
    (0.19,0.16,0.12,1.0), # bronze frames
    (0.75,0.71,0.63,1.0), # stone
]

def scene_for(vs, faces, mats, uvs, stem):
    v=np.asarray(vs,dtype=np.float64)/100.0
    f=np.asarray(faces,dtype=int)
    mat_idx=np.asarray(mats,dtype=int)
    uv=np.asarray(uvs,dtype=float)
    scene=trimesh.Scene()
    for slot in sorted(set(mat_idx)):
        select=f[mat_idx==slot]
        # float32 is used for GLB coordinates; one old source triangle is
        # sub-float32 precision and must be skipped in this exchange format.
        rounded=v.astype(np.float32).astype(np.float64)
        pts=rounded[select]
        area=np.linalg.norm(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]),axis=1)*.5
        select=select[area>1e-12]
        geom=trimesh.Trimesh(vertices=v,faces=select,process=False)
        material=trimesh.visual.material.PBRMaterial(
            name=f"MaterialSlot_{slot}_{ORIGINAL['material_slots'][slot]}".replace("/","_"),
            baseColorFactor=palette[slot],metallicFactor=0.0,roughnessFactor=.8)
        geom.visual=trimesh.visual.texture.TextureVisuals(uv=uv,material=material)
        scene.add_geometry(geom,geom_name=f"MaterialSlot_{slot}",
                           node_name=f"MaterialSlot_{slot}")
    scene.metadata={
        "name":stem,
        "county_id":"785705",
        "original_pivot_cm":ORIGINAL["pivot"],
        "source_local_units":"metres",
        "material_slot_count":"6",
        "source_observed":"garage, raised entry, stone stairs and iron guard",
        "exact_sizes":"INFERRED",
    }
    return scene

combined=scene_for(result["vertices"],result["triangles"],
                   result["tri_mat"],result["uv0_m"],"1448_combined_EntryGarageR02")
FULL_GLB.write_bytes(combined.export(file_type="glb"))
standalone=scene_for(addition_v,addition_t,addition_m,addition_uv,
                     "1448_EntryGarageStairGuard_ATTACH")
ADDON_GLB.write_bytes(standalone.export(file_type="glb"))
print(json.dumps({
    "combined_glb":str(FULL_GLB),"add_on_glb":str(ADDON_GLB),
    "native_json":str(FULL_JSON),
    "new_3d_elements":feature_stats,
    "new_triangles":len(addition_t),
    "total_triangles":len(result["triangles"]),
    "same_local_pivot_cm":result["pivot"],
    "material_slots":len(result["material_slots"]),
},indent=2))
