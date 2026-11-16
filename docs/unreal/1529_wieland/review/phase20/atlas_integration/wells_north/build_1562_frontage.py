"""Offline copy-only 1562 N Wells P17RZ_777737 facade geometry, metres."""
from pathlib import Path
import json
import math
import numpy as np
import trimesh
from trimesh.visual.material import PBRMaterial

HERE = Path(__file__).resolve().parent
SOURCE = Path("E:/Wieland1529_site_data/phase17/meshes_zone12_clean/P17RZ_777737.json")
OUT = HERE / "P17RZ_777737_1562_Wells_Foxtrot_Frontage_REPLACEMENT.glb"
META = HERE / "P17RZ_777737_1562_Wells_import.json"
raw = json.loads(SOURCE.read_text(encoding="utf-8"))
vertices = np.array(raw["vertices"], dtype=np.float64) * .01
tris = np.array(raw["triangles"], dtype=np.int64)
slots = np.array(raw["tri_mat"], dtype=np.int64)

# Retain measured source boundary/roof, including existing high roof features.
# The original eastern street-facing opaque wall is replaced by a storefront.
scene = trimesh.Scene()
materials = [
    PBRMaterial(name="00_P17_Z_777737_white_masonry", baseColorFactor=[228, 225, 214, 255], metallicFactor=0.0, roughnessFactor=.84),
    PBRMaterial(name="01_P17_Roof_Flat", baseColorFactor=[97, 103, 100, 255], metallicFactor=0.0, roughnessFactor=.87),
    PBRMaterial(name="02_P17_Mast_White_and_storefront_frame", baseColorFactor=[25, 30, 31, 255], metallicFactor=.53, roughnessFactor=.37),
]
counts = [0, 0, 0]

def add_mesh(name, mesh, slot):
    mesh.visual = trimesh.visual.TextureVisuals(material=materials[slot])
    scene.add_geometry(mesh, geom_name=name, node_name=name)
    counts[slot] += len(mesh.faces)

def box(name, x0, x1, y0, y1, z0, z1, slot):
    if min(x1-x0, y1-y0, z1-z0) <= 0.0005:
        return
    b = trimesh.creation.box(extents=[x1-x0,y1-y0,z1-z0])
    b.apply_translation([(x1+x0)/2,(y1+y0)/2,(z1+z0)/2])
    add_mesh(name,b,slot)

for slot in (0, 1):
    keep = []
    for i, tr in enumerate(tris):
        if int(slots[i]) != slot:
            continue
        xyz = vertices[tr]
        # Preserve all measured roof and other faces; remove broad east-facing
        # facade panels only. Exact polygon bounds remain unchanged.
        span = np.ptp(xyz, axis=0)
        near_east_face = (slot == 0 and xyz[:,0].mean() > 6.60
                          and span[0] < 0.23 and span[2] > 1.0)
        if not near_east_face:
            keep.append(i)
    if keep:
        m = trimesh.Trimesh(vertices=vertices, faces=tris[keep], process=False)
        add_mesh("Measured_P17_source_slot_%02d" % slot, m, slot)

# Source body: east street face lies near x=+6.70 m, with y from -11.85 to
# +12.60 m, z=-1.00 m (grade reference) to about +4.96 m (roof edge).
east = 6.73
y0, y1 = -11.84, 12.57
ground = -1.000
parapet = 4.96
facade = east + .012
glass = east + .045
frame = east + .085
white = 0
metal = 2

# Low, white-painted brick storefront with a broad sign-band parapet.
# Source photo: long continuous pale sign band, three charcoal canvas awnings,
# leftmost masonry panel and recessed glass entry left of centre.
box("White_parapet_sign_band", facade-.10, facade+.095, y0, y1, 2.57, parapet-.11, white)
box("Roofline_stone_coping", facade-.21, facade+.13, y0, y1, parapet-.11, parapet+.015, white)
box("Roofline_upper_fillet", facade-.17, facade+.14, y0, y1, parapet-.31, parapet-.27, white)
box("Storefront_white_brick_base", facade-.07, facade+.11, y0, y1, ground, -.76, white)
box("Street_left_white_brick_pier", facade-.10, facade+.095, y0, -8.15, ground, 2.70, white)

# Front glazing is separate dark-gray transparent-like geometry, encoded as
# matte dark panes in slot 2 (prime may reassign to glazing material by submesh).
# Deep entrance at y~-6.8; photo has a narrow vertical double-glass entry.
openings = [
    ("entry", -8.08, -5.15),
    ("west_bay", -5.03, -0.37),
    ("main_bay", -.26, 5.17),
    ("corner_bay", 5.29, 11.99)
]
for label,lo,hi in openings:
    # Border framing and glazed panels are real subdivided planes within the bay.
    box(label+"_head", frame-.08, frame+.08, lo, hi, 2.05, 2.16, metal)
    box(label+"_sill", frame-.07, frame+.09, lo, hi, -.71, -.60, metal)
    box(label+"_left_jamb", frame-.075, frame+.095, lo, lo+.065, -.75, 2.18, metal)
    box(label+"_right_jamb", frame-.075, frame+.095, hi-.065, hi, -.75, 2.18, metal)
    # Horizontal mid-rail and high narrow transom, as on the source building.
    box(label+"_meeting_rail", frame-.045, frame+.08, lo, hi, .57, .635, metal)
    box(label+"_transom_rail", frame-.045, frame+.08, lo, hi, 1.64, 1.69, metal)
    divisions = 2 if label=="entry" else (3 if label=="west_bay" else 4)
    for i in range(1,divisions):
        yy = lo+(hi-lo)*i/divisions
        box(label+"_mullion_"+str(i), frame-.06, frame+.083, yy-.029, yy+.029, -.71, 2.15, metal)
    # Opaque dark panes avoid source-photo texture while representing glazing.
    for i in range(divisions):
        a=lo+(hi-lo)*i/divisions+.075
        b=lo+(hi-lo)*(i+1)/divisions-.075
        box(label+"_glazing_"+str(i), glass-.018, glass+.009, a, b, -.57, 2.045, metal)

# Recessed narrow single door within the entry glazing, with threshold and pull.
box("Entry_recess_sill", east-.31, east+.08, -7.06, -6.16, ground+.045, ground+.145, white)
box("Entry_door_dark_outline", east+.095, east+.16, -7.03, -6.21, -.77, 1.72, metal)
box("Entry_vertical_pull", east+.17, east+.23, -6.42, -6.37, -.03, .59, metal)
box("Panel_posting_left", frame-.04, frame+.07, -10.48, -8.89, -.22, 1.30, metal)

# Three distinct deep black awnings, not a repeated procedural window grid.
awnings = [
    ("left", -8.2, -1.73),
    ("center", -1.43, 5.31),
    ("right", 5.64, 12.05)
]
for label,lo,hi in awnings:
    box("Awning_"+label+"_top", east+.03, east+.53, lo, hi, 2.46, 2.59, metal)
    box("Awning_"+label+"_nose", east+.51, east+.57, lo, hi, 2.00, 2.52, metal)
    box("Awning_"+label+"_end_left", east+.06, east+.55, lo, lo+.09, 2.00, 2.54, metal)
    box("Awning_"+label+"_end_right", east+.06, east+.55, hi-.09, hi, 2.00, 2.54, metal)

# White separating masonry piers and base brick band beneath display bays.
for idx, (lo,hi) in enumerate([(-5.15,-5.03),(-.37,-.26),(5.17,5.29),(11.99,12.57)]):
    box("White_masonry_pier_"+str(idx),facade-.065,facade+.13,lo,hi,ground,2.58,white)
box("Left_end_white_brick_return", facade-.065, facade+.095, y0, -8.17, ground, 2.69, white)

# Broad ground-floor black patio screening on right, visible in full photo.
box("Patio_fence_upper", east+.68, east+.79, -.55, 11.87, .045, .22, metal)
box("Patio_fence_lower", east+.68, east+.79, -.55, 11.87, -.72, -.59, metal)
for idx in range(21):
    yy=-.55+idx*(12.42/20)
    box("Patio_fence_vertical_"+str(idx),east+.68,east+.79,yy,yy+.055,-.72,.24,metal)
for idx,z in enumerate([-.47,-.24,-.02]):
    box("Patio_fence_horizontal_"+str(idx),east+.72,east+.81,-.55,11.87,z,z+.055,metal)

# GLB contains no photographs, textures or fonts. Original local coordinates
# are retained; caller places it at source P17 pivot with zero rotation/scale.
scene.export(OUT)
receipt = {
    "source": str(SOURCE),
    "original_ue_actor": "/Game/Wieland1529/Surroundings/L_Surroundings_P17.L_Surroundings_P17:PersistentLevel.StaticMeshActor_28",
    "original_actor_label": "P17Z_777737",
    "original_ue_mesh": "/Game/Wieland1529/Surroundings/P17/BuildingsClean/P17RZ_777737.P17RZ_777737",
    "source_pivot_cm": raw["pivot"],
    "source_local_bounds_cm": [np.min(vertices,axis=0).tolist(),np.max(vertices,axis=0).tolist()],
    "source_triangles": int(len(tris)),
    "output_glb": str(OUT),
    "geometry_triangles_by_material_slot": counts,
    "source_ue_material_slots_in_order": [
        "/Game/Wieland1529/Surroundings/P17/Materials/MI_P17_Z_777737",
        "/Game/Wieland1529/Surroundings/P17/Materials/MI_P17_Roof_Flat",
        "/Game/Wieland1529/Surroundings/P17/Materials/MI_P17_Mast_White"
    ],
    "import_notes": "GLB dimensions in metres; same local pivot as P17RZ_777737; replacement mesh on original actor with existing transform (-8959.23,-5016.7,57.54) cm, rotation 0, scale 1; preserve original source asset and hide source if using separate actor. Mesh primitive 2 represents dark metal and panes; selectively convert pane objects to UE glazing material if desired.",
    "provenance": "Original Foxtrot 1562 N Wells 6720x4480 photo privately observed; publication 2024-09-18; capture date and rights unverified. Architectural geometry only; NO source textures.",
}
META.write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"glb":str(OUT),"bytes":OUT.stat().st_size,"actor":receipt["original_actor_label"],"source_pivot_cm":raw["pivot"],"slot_triangles":counts},indent=2))
