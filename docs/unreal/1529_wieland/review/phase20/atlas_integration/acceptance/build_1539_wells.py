"""Copy-only GLB: original P17RZ_780979 measured envelope and historic Wells front."""
import json
import numpy as np
import trimesh
from pathlib import Path
from trimesh.visual.material import PBRMaterial

OUT=Path(__file__).resolve().parent
SRC=Path(r"E:\Wieland1529_site_data\phase17\meshes_zone12_clean\P17RZ_780979.json")
d=json.loads(SRC.read_text(encoding="utf-8"))
v=np.asarray(d["vertices"],float)/100
tris=np.asarray(d["triangles"],dtype=int)
ids=np.asarray(d["tri_mat"],dtype=int)
assert len(tris)==len(ids)==10
materials=[
    ("00_Stone_Greystone", [182,171,149,255],0.92),
    ("01_Existing_Roof_Keep", [67,64,62,255],0.95),
    ("02_Dark_Metal", [46,44,43,255],0.74),
    ("03_Glass", [48,65,74,255],0.27),
    ("04_Dark_Window_Frames", [45,43,40,255],0.63),
    ("05_Pale_Stone_Trim", [205,195,172,255],0.89)
]
parts=[[] for _ in range(6)]
def put(mid,mesh):
    if mesh is None:return
    if not isinstance(mesh,trimesh.Trimesh):raise ValueError(type(mesh))
    parts[mid].append(mesh)
def block(mid,x0,x1,y0,y1,z0,z1):
    if x1<=x0 or y1<=y0 or z1<=z0:raise ValueError((x0,x1,y0,y1,z0,z1))
    box=trimesh.creation.box(extents=[x1-x0,y1-y0,z1-z0])
    box.apply_translation([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2])
    put(mid,box)
def seg(mid,x0,x1,y0,y1,z0,z1):block(mid,x0,x1,y0,y1,z0,z1)
def rounded_arch(mid,cx,y,zbottom,w,h,thickness=0.095):
    # segmented stone arch. Exterior silhouette is source-observed, segment resolution inferred.
    radius=w/2
    for k in range(15):
        a=np.pi*k/15
        b=np.pi*(k+1)/15
        xa=cx+radius*np.cos(a)
        xb=cx+radius*np.cos(b)
        za=zbottom+radius*np.sin(a)
        zb=zbottom+radius*np.sin(b)
        dx, dz=xb-xa,zb-za
        beam=trimesh.creation.box(extents=[np.hypot(dx,dz)+0.04,thickness,0.13])
        # box axis length local x, rotate about Y so profile runs along segment.
        ang=np.arctan2(dz,dx)
        rot=trimesh.transformations.rotation_matrix(-ang,[0,1,0])
        beam.apply_transform(rot)
        beam.apply_translation([(xa+xb)/2,y,(za+zb)/2])
        put(mid,beam)

# Retain exact original 22 vertices, 10 triangles, original triangulation and pivot.
for mid,orig in [(0,0),(1,1)]:
    faces=tris[ids==orig]
    if len(faces):put(mid,trimesh.Trimesh(vertices=v.copy(),faces=faces,process=False))

# Street/Wells facade is west-facing +Y (level axes: north -X, east -Y).
# Original west frontage is a slightly angled 6.44m wide face at Y ~1183.2-1185.9 cm.
# Any added projection stays in front of that wall; no original roof or walls replaced.
x0,x1=-3.2797,3.1585
y_face=11.86
front=y_face+0.06
left=(-3.14,-0.10)
right=(0.05,3.01)
zbase=-0.96

# Photo: four-storey pale greystone with left projecting stone bay,
# right narrower window/entry axis, deep belt courses and carved lintels.
# Cladding/relief follows existing measured main body; does not introduce new footprint.
block(0,x0+0.08,x1-0.08,y_face,y_face+0.09,zbase,12.10)
# Horizontal original masonry belt courses, moderately proud; left bay two zones.
for z,height in [(2.46,0.18),(5.45,0.16),(8.43,0.15),(11.54,0.26)]:
    block(5,x0+0.06,x1-0.06,front,front+0.17,z,z+height)
# Rusticated corner quoins and stone bay projection.
for bx in [x0+0.18,-0.24,0.12,x1-0.26]:
    block(5,bx,bx+0.16,front,front+0.20,zbase,11.8)
block(0,left[0],left[1],front,front+0.21,3.02,11.6)
# Dark floor shelf above storefront / under projecting bay.
block(5,left[0]-0.07,left[1]+0.07,front+0.07,front+0.35,2.87,3.10)
block(5,left[0]-0.07,left[1]+0.07,front+0.07,front+0.35,11.48,11.77)

def window(cx,z,w,h,projection=0.30,arch=False):
    ya=front+projection
    # Dark deeply recessed pane with four sides and lintel.
    block(3,cx-w/2,cx+w/2,ya-0.06,ya-0.01,z,z+h)
    fw=0.085
    block(4,cx-w/2-fw,cx-w/2+0.015,ya-0.05,ya+0.045,z-0.04,z+h+0.05)
    block(4,cx+w/2-0.015,cx+w/2+fw,ya-0.05,ya+0.045,z-0.04,z+h+0.05)
    block(4,cx-w/2-fw,cx+w/2+fw,ya-0.05,ya+0.045,z+h,z+h+0.10)
    block(4,cx-w/2-fw,cx+w/2+fw,ya-0.05,ya+0.045,z-0.08,z)
    block(4,cx-0.025,cx+0.025,ya+0.01,ya+0.06,z,z+h)
    block(5,cx-w/2-0.13,cx+w/2+0.13,ya+0.01,ya+0.21,z-0.15,z-0.02)
    if arch:rounded_arch(5,cx,ya+0.08,z+h,w+0.24,0.18)
    else:block(5,cx-w/2-0.11,cx+w/2+0.11,ya+0.015,ya+0.15,z+h+0.11,z+h+0.25)

# Bay opening pattern drawn from original street photograph: tall arched main
# left opening, paired narrower right-stack openings, attic dormer / steep cap.
window(-1.80,3.70,1.55,2.10,0.34,True)
window(-1.80,6.82,1.43,1.80,0.34,False)
window(1.54,3.65,1.04,1.68,0.12,False)
window(1.54,6.70,1.04,1.82,0.12,False)
window(1.54,9.69,1.04,1.45,0.12,False)
window(-1.80,9.69,1.29,1.58,0.34,True)

# Street door right side visible in photograph, and stone portal.
cx=1.48
block(4,cx-0.68,cx+0.68,front+0.13,front+0.21,zbase+0.12,2.15)
block(3,cx-0.48,cx+0.48,front+0.225,front+0.245,zbase+0.17,1.98)
for xx in (cx-0.72,cx+0.65):
    block(5,xx,xx+0.08,front+0.17,front+0.34,zbase+0.10,2.31)
block(5,cx-0.78,cx+0.81,front+0.17,front+0.38,2.29,2.56)
block(2,cx-0.12,cx-0.08,front+0.29,front+0.37,0.42,0.48)

# Attic cornice visible as a strong dark horizontal return.
block(2,left[0]-0.12,x1-0.04,front+0.08,front+0.41,11.67,11.92)
for xx in np.linspace(x0+0.2,x1-0.2,17):
    block(5,xx-0.055,xx+0.055,front+0.06,front+0.21,11.40,11.66)
# Projecting top small bay and clipped slate cap within original measured roof
# envelope; does NOT delete or move original rear roof planes.
block(0,-2.73,-0.82,front+0.09,front+0.37,11.90,13.53)
window(-1.78,12.09,0.92,1.08,0.25,True)
block(2,-2.84,-0.70,front+0.11,front+0.44,13.47,13.63)

# Preserve six deterministic material semantic slots in GLB scene.
scene=trimesh.Scene()
for idx,(name,color,rough) in enumerate(materials):
    sub=trimesh.util.concatenate(parts[idx]) if parts[idx] else trimesh.Trimesh(vertices=np.zeros((0,3)),faces=np.zeros((0,3),dtype=int))
    mat=PBRMaterial(name=name,baseColorFactor=np.array(color,dtype=np.uint8),roughnessFactor=rough,metallicFactor=0.0)
    sub.visual=trimesh.visual.TextureVisuals(material=mat)
    scene.add_geometry(sub,geom_name=name,node_name=name)
outfile=OUT/"1539_N_Wells_County780979_HistoricFront_Copy.glb"
outfile.write_bytes(scene.export(file_type="glb"))
receipt={
  "output":str(outfile),
  "original_ue_actor":"P17Z_780979",
  "original_ue_actor_path":"/Game/Wieland1529/Surroundings/L_Surroundings_P17.L_Surroundings_P17:PersistentLevel.StaticMeshActor_52",
  "original_ue_mesh":"/Game/Wieland1529/Surroundings/P17/BuildingsClean/P17RZ_780979.P17RZ_780979",
  "original_native_json":str(SRC),
  "county_id":"780979",
  "original_pivot_cm":d["pivot"],
  "original_actor_rotation_deg":[0,0,0],
  "original_actor_scale":[1,1,1],
  "glb_coordinates":"local metres, preserve original actor loc [-1198.47,-9992.72,32.16] cm",
  "material_slots":[x[0] for x in materials],
  "retained_source_triangles":len(tris),
  "built_triangles":int(sum(len(z.faces) for z in scene.geometry.values())),
  "historical_four_story_front_only":True,
  "rear_addition_created":False,
  "photo":"1539_N_Wells__existing_photo_2025_yimby.jpg / publication 2025-07-25, capture date unknown; photo not used as texture"
}
(OUT/"1539_N_Wells_import_receipt.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
print(json.dumps(receipt,indent=2))
