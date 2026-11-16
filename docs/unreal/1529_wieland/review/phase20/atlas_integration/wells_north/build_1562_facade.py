"""Copy-only native GLB facade replacement for 1562 N Wells.

Retains the measured 2022 P17 source pivot, walls and roof; replaces the Wells-facing
wall with individually modeled photographed 2024 facade components. No image textures.
Only writes alongside this script. No engine interaction.
"""
from pathlib import Path
import json
import hashlib
import numpy as np
import trimesh

HERE = Path(__file__).resolve().parent
SRC = Path("E:/Wieland1529_site_data/phase17/meshes_zone12_clean/P17RZ_777737.json")
OUT = HERE / "P17RZ_777737_1562_Wells_Foxtrot_Architectural_REPLACEMENT.glb"
META = HERE / "P17RZ_777737_1562_Wells_Foxtrot_Architectural_REPLACEMENT.json"

data = json.loads(SRC.read_text(encoding="utf8"))
vs = np.asarray(data["vertices"], dtype=np.float64) * 0.01  # P17 source local cm to GLB m
tris = np.asarray(data["triangles"], dtype=np.int64)
materials = np.asarray(data["tri_mat"], dtype=np.int64)
scene = trimesh.Scene()

# Existing material indices 0..2 retained in sequence; new physical facade elements
# are appended 3..6 with explicit material names (no source-image texture).
palette = [
    ("P17_OriginalWall_Slot0", [174, 173, 166, 255]),
    ("P17_OriginalRoof_Slot1", [82, 85, 85, 255]),
    ("P17_OriginalMast_Slot2", [228, 228, 223, 255]),
    ("1562_WhiteBrick", [221, 219, 208, 255]),
    ("1562_WhitePlaster", [238, 234, 225, 255]),
    ("1562_DarkMetal_Awnings", [30, 35, 38, 255]),
    ("1562_ClearStorefrontGlass", [81, 116, 124, 175]),
]

def matmesh(name, vertices, faces, slot):
    vv = np.asarray(vertices, dtype=np.float64)
    ff = np.asarray(faces, dtype=np.int64)
    if not len(ff):
        return
    mesh = trimesh.Trimesh(vertices=vv, faces=ff, process=False)
    mesh.visual = trimesh.visual.TextureVisuals(
        material=trimesh.visual.material.PBRMaterial(
            name=palette[slot][0],
            baseColorFactor=np.asarray(palette[slot][1], dtype=np.float64) / 255,
            metallicFactor=0.65 if slot == 5 else 0.0,
            roughnessFactor=0.42 if slot == 5 else 0.86 if slot in (0, 3, 4) else 0.22,
            alphaMode="BLEND" if slot == 6 else "OPAQUE",
            doubleSided=slot == 6,
        )
    )
    scene.add_geometry(mesh, geom_name=f"slot{slot}_{name}", node_name=f"slot{slot}_{name}")

# P17 source has 36 triangles: the only long +X wall is source triangles 4,5.
# Preserve all other original triangles exactly, including flat roof, rooftop masts,
# party walls and measured footprint, in the same pivot-local coordinates.
for slot in (0, 1, 2):
    keep = [i for i, value in enumerate(materials) if int(value) == slot and i not in (4, 5)]
    if keep:
        matmesh("original_preserved", vs, tris[keep], slot)

face = vs[tris[[4, 5]].reshape(-1)]
front_x = float(face[:, 0].mean())
ymin, ymax = float(face[:, 1].min()), float(face[:, 1].max())
zbottom = float(face[:, 2].min())
ztop = float(face[:, 2].max())
width = ymax - ymin
height = ztop - zbottom

# The east-facing wall is slightly skewed in plan, as established by P17.
# Use original end-edge vertices to retain the facade plane/footprint.
bottom_front = face[np.isclose(face[:, 2], zbottom, atol=.001)]
if not len(bottom_front):
    raise ValueError("Source front facade base not found")
low_end = bottom_front[np.argmin(bottom_front[:, 1])]
high_end = bottom_front[np.argmax(bottom_front[:, 1])]
def xyz(u, depth, z):
    # u is normalized from south to north; +depth projects toward Wells (+X)
    return np.array([
        (1-u)*low_end[0]+u*high_end[0]+depth,
        (1-u)*low_end[1]+u*high_end[1],
        zbottom+z,
    ], dtype=np.float64)

def quad(label, a, b, z0, z1, offset, slot, thickness=.015):
    """A solid, visible wall panel in u/z with positive street projection."""
    if b <= a or z1 <= z0: return
    pts = [xyz(a, offset, z0), xyz(b, offset, z0),
           xyz(b, offset, z1), xyz(a, offset, z1)]
    behind = [p - [thickness, 0, 0] for p in pts]
    verts = np.array(pts + behind)
    faces = [[0,1,2],[0,2,3],[6,5,4],[7,6,4],
             [0,4,5],[0,5,1],[1,5,6],[1,6,2],
             [2,6,7],[2,7,3],[3,7,4],[3,4,0]]
    matmesh(label, verts, faces, slot)

def line(label, a, b, z0, z1, depth, slot, thick=.05):
    quad(label, a, b, z0, z1, depth, slot, thick)

# Architectural photo proportions: low white brick wall and tall plain plaster
# sign fascia beneath thin horizontal cap; three wide black awning/shopfront bays.
# Details are normalized to the *measured* source storefront width and vertical extent.
glass_sill = .12 * height
window_head = .545 * height
awning_lo = .56 * height
awning_hi = .695 * height
fascia_lo = .705 * height
cornice_low = .953 * height

# Solid upper mass (white plaster) and photograped three-line parapet/coping.
quad("continuous_plaster_sign_fascia", 0, 1, fascia_lo, cornice_low, .007, 4)
quad("upper_parapet", 0, 1, cornice_low, height, .010, 4)
for j,(z,h,off) in enumerate(((.955*height,.019*height,.035),
                              (.977*height,.012*height,.049),
                              (.993*height,.007*height,.064))):
    line(f"cornice_shadow_reveal_{j}",0,1,z,min(height,z+h),off,4)

# Shopfronts: distinct left bay with door, broad center merchandising glazing,
# north/right shopfront; common white brick piers and separated awnings.
bays=[(.105,.377),(.410,.738),(.767,.977)]
spans=[(0,bays[0][0])]+[(bays[i][1],bays[i+1][0]) for i in range(2)]+[(bays[-1][1],1)]
for j,(lo,hi) in enumerate(spans):
    quad(f"white_brick_pier_{j}",lo,hi,0,fascia_lo,.024,3)
for j,(lo,hi) in enumerate(bays):
    quad(f"window_apron_{j}",lo,hi,0,glass_sill,.026,3)
    quad(f"glazing_{j}",lo+.006,hi-.006,glass_sill,window_head,.054,6,.009)
    # Black storefront frames, transoms and paired vertical mullions.
    frame=.005
    line(f"glazing_left_jamb_{j}",lo,lo+frame,glass_sill,window_head,.087,5)
    line(f"glazing_right_jamb_{j}",hi-frame,hi,glass_sill,window_head,.087,5)
    line(f"glazing_head_{j}",lo,hi,window_head-.022,window_head,.088,5)
    line(f"glazing_base_{j}",lo,hi,glass_sill,glass_sill+.020,.088,5)
    for k,fraction in enumerate(([.35,.70] if j==0 else [.30,.61] if j==1 else [.53])):
        u=lo+(hi-lo)*fraction
        line(f"glazing_mullion_{j}_{k}",u-.0025,u+.0025,glass_sill,window_head,.090,5)
    line(f"transom_{j}",lo,hi,glass_sill+.29*height,
         glass_sill+.30*height,.092,5)
    # awning front fascia + angled soffit/slope with return sides.
    line(f"awning_fascia_{j}",lo-.007,hi+.007,
         awning_lo,awning_hi,.205,5,.078)
    # Provide a visible awning projection; triangular pitch simplified by layered
    # bars under long continuous storefront black bands from source photo.
    line(f"awning_lower_edge_{j}",lo-.009,hi+.009,
         awning_lo-.012*height,awning_lo+.008*height,.585,5,.040)
    awning_top=np.array([xyz(lo-.007,.205,awning_hi),xyz(hi+.007,.205,awning_hi),
                         xyz(hi+.007,.585,awning_lo),xyz(lo-.007,.585,awning_lo)])
    matmesh(f"awning_sloped_roof_{j}",awning_top,[[0,1,2],[0,2,3]],5)

# Street entry is within left portion of storefront, recessed black-framed glass
# with full door height, vertical pulls and lintel. No invented upper-story windows.
door0,door1=.224,.284
quad("entry_glass",door0,door1,0,window_head,.135,6,.010)
line("entry_left_post",door0,door0+.003,0,window_head,.175,5)
line("entry_right_post",door1-.003,door1,0,window_head,.175,5)
line("entry_threshold",door0,door1,0,.012*height,.179,5)
line("entry_header",door0,door1,window_head-.016*height,window_head,.182,5)
line("entry_pull",door1-.010,door1-.007,.12*height,.31*height,.195,5)

# Light masonry pilaster bases and exposed north/south end returns.
for j,u in enumerate((0,1)):
    line(f"outer_end_reveal_{j}",max(0,u-.002),min(1,u+.002),
         0,fascia_lo,.075,3)
line("masonry_course_band",0,1,fascia_lo-.010*height,
     fascia_lo,.051,3)

# Preserve GLB pivot by keeping all vertices local and importing/placing
# directly at P17Z_777737 actor transform (never world-align geometry twice).
OUT.parent.mkdir(parents=True, exist_ok=True)
scene.export(OUT)
receipt={
    "address":"1562 N Wells St, Chicago, IL, USA",
    "mode":"copy-only full P17 replacement; no Unreal calls",
    "source_mesh_json":str(SRC),
    "source_mesh_sha256":hashlib.sha256(SRC.read_bytes()).hexdigest(),
    "source_asset":"/Game/Wieland1529/Surroundings/P17/BuildingsClean/P17RZ_777737.P17RZ_777737",
    "source_actor":"P17Z_777737",
    "source_actor_path":"/Game/Wieland1529/Surroundings/L_Surroundings_P17.L_Surroundings_P17:PersistentLevel.StaticMeshActor_28",
    "source_actor_location_cm":[-8959.23,-5016.7,57.54],
    "source_actor_rotation_deg":[0,0,0],
    "source_actor_scale":[1,1,1],
    "source_pivot_cm":data["pivot"],
    "source_local_bbox_cm":[(np.asarray(data["vertices"]).min(axis=0)).tolist(),(np.asarray(data["vertices"]).max(axis=0)).tolist()],
    "glb_local_units":"metres",
    "front_face":"east (+X) Wells-facing",
    "building_roof_and_remaining_original_triangles":"preserved",
    "source_street_wall_triangles_replaced":[4,5],
    "front_face_ymin_ymax_m":[ymin,ymax],
    "front_face_bottom_top_m":[zbottom,ztop],
    "materials_order":[x[0] for x in palette],
    "source_slots_preserved":[0,1,2],
    "new_slots_appended":[3,4,5,6],
    "features":["white brick ground piers","three full storefront glass bays",
                "one glazed entry with metal frame and pull",
                "three projecting dark awnings with soffits",
                "continuous clean white parapet and horizontal cornice"],
    "observational_reference":"2024 publisher-supplied original 6720x4480 photo, source imagery used only for visual observations; not embedded",
    "source_photograph_republication":"uncleared; no photos/textures included",
    "import_instruction":"Import GLB as a new StaticMesh; use meters->Unreal cm scaling (100x if importer does not convert), assign actor transform of P17Z_777737; swap copied asset into that actor only; retain original asset for rollback. Keep source materials first three slots and map appended slots to seamless color-bound masonry/plaster/metal/glass materials.",
}
META.write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf8")
print(json.dumps({"glb":str(OUT),"bytes":OUT.stat().st_size,
  "actor":receipt["source_actor"],"asset":receipt["source_asset"],
  "source_pivot_cm":data["pivot"],"material_slots":receipt["materials_order"],
  "glb_sha256":hashlib.sha256(OUT.read_bytes()).hexdigest()},indent=2))
