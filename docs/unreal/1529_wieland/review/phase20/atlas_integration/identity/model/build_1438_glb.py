"""Copy-only native NDF_786720 GLB for 1438 N Wieland; no editor access.

Source mesh in Unreal centimetres, pivot preserved. Native 6-slot material
semantics retained. Original geometry remains in the glTF replacement, except
inferred old street facade patches replaced with observed architectural features.
"""
import json
import numpy as np
import trimesh
from pathlib import Path

OUT = Path(__file__).resolve().parent
SRC = Path("E:/Wieland1529_site_data/phase20/nearby_detail/meshes_facade/NDF_786720.json")
DOC = json.loads(SRC.read_text(encoding="utf-8"))
VERT = np.array(DOC["vertices"], dtype=np.float64) / 100.0
TRIS = np.array(DOC["triangles"], dtype=np.int64)
MATS = np.array(DOC["tri_mat"], dtype=np.int64)
PIVOT = DOC["pivot"]
assert len(VERT) == 6228 and len(TRIS) == 2076 and len(MATS) == 2076
assert np.allclose(PIVOT, [14775.28, 3076.65, -38.43])

# Coordinates in metric, in the ORIGINAL UE local actor basis: x = north /
# facade width; y = east / depth, -y = street; z up.
MIN = VERT.min(axis=0)
MAX = VERT.max(axis=0)
X0, X1 = -3.3027, 3.3544
YFRONT = -11.7563
ZTOP = float(MAX[2])
assert abs(ZTOP-15.7982) < .001

scene = trimesh.Scene()
GEOMETRIES = {i: [] for i in range(6)}
MAT = [
    ("00_Wall_RedBrick", [145, 66, 49, 255]),
    ("01_Roof_Measured", [72, 76, 77, 255]),
    ("02_Metal_IronRails", [38, 40, 42, 255]),
    ("03_Glass_Smoked", [51, 68, 75, 210]),
    ("04_Frame_DarkBronze", [77, 60, 47, 255]),
    ("05_Trim_Limestone", [201, 186, 164, 255]),
]

def gltf_coords(points):
    p = np.asarray(points, dtype=float)
    # UE left-hand Z-up to glTF right-hand Y-up, preserving scale and local
    # origin; importer restores handedness on GLB load.
    return np.stack([p[..., 0], p[..., 2], -p[..., 1]], axis=-1)

def add_mesh(name, vertex, face, material):
    mesh = trimesh.Trimesh(vertices=gltf_coords(vertex), faces=np.asarray(face, dtype=int),
                           process=False, validate=False)
    color = MAT[material][1]
    mesh.visual = trimesh.visual.ColorVisuals(mesh, vertex_colors=np.tile(color, (len(mesh.vertices), 1)))
    GEOMETRIES[material].append(mesh)

def box(name, cx, cy, cz, sx, sy, sz, material):
    if min(sx, sy, sz) <= 0: return
    cube = trimesh.creation.box(extents=(sx, sy, sz))
    cube.apply_translation((cx, cy, cz))
    add_mesh(name, cube.vertices, cube.faces, material)

def bar(name, x0,y0,z0,x1,y1,z1,r, material):
    a, b = np.array([x0,y0,z0]), np.array([x1,y1,z1])
    d = b-a
    if np.linalg.norm(d) < 1e-6: return
    tube = trimesh.creation.cylinder(radius=r, height=float(np.linalg.norm(d)), sections=8)
    tube.apply_transform(trimesh.geometry.align_vectors([0,0,1], d))
    tube.apply_translation((a+b)/2)
    add_mesh(name,tube.vertices,tube.faces,material)

# Preserve all 2022 measured massing and roof-top triangulation, discard only
# the inferred windowed street-facing wall patches and place replacement at
# their original plane. Non-front rear, party wall, roof remain native.
removed = 0
for m in range(6):
    faces = TRIS[MATS == m]
    # Street wall polygons lie on y~-11.75m; preserve the roof/other faces.
    fvertex = VERT[faces]
    is_front = (fvertex[:,:,1].mean(axis=1) < -11.22) & (fvertex[:,:,2].min(axis=1) < 15.3)
    # Remove all old street-facing inferred wall/window system, including
    # recesses, while keeping street-facing roof parapet/tier.
    keep = ~is_front
    removed += int(np.sum(is_front))
    if int(np.sum(keep)):
        add_mesh(f"Native_{MAT[m][0]}", VERT, faces[keep], m)

# STREET ELEVATION: 3 axes, 3 upper window tiers. Keep native top, overall
# source massing width/depth, and side walls; dimensional detailing from
# supplied photo is observational, not survey.
Y_FACE = -11.72    # inside original measured street plane / bounds
Y_DETAIL = -11.745
CX = (X0 + X1) / 2
WIDTH = X1-X0

# Full red-brick wall, as shallow layer with all architectural openings
# expressed in actual 3D relief. Recessed glazing sits behind projecting
# stone bands and exterior frame trim.
box("RedBrick_front_skin", CX, Y_FACE+.009, 7.45,
    WIDTH-.06, .018, 14.70, 0)
# Limestone base / tiered stone composition visible in source.
box("Limestone_base_belt",CX,Y_DETAIL,1.32,WIDTH-.06,.025,.35,5)
box("Limestone_mid_belt", CX,Y_DETAIL,4.14,WIDTH-.04,.028,.27,5)
box("Limestone_tier_belt_2",CX,Y_DETAIL,7.70,WIDTH-.04,.028,.24,5)
box("Limestone_tier_belt_3",CX,Y_DETAIL,11.22,WIDTH-.04,.028,.24,5)
box("Limestone_upper_coping",CX,Y_DETAIL,14.83,WIDTH-.06,.024,.28,5)
box("Limestone_upper_cap", CX,Y_DETAIL,15.42,WIDTH-.12,.024,.18,5)

for xi, axisx in enumerate((-2.12,0.03,2.18)):
    # 3 high vertical axes x 3 real upper tiers.
    for fi,(mid,h) in enumerate(((5.82,2.09),(9.24,2.08),(12.60,2.12))):
        w = 1.41
        # Dark recessed glazing, separate central mullion and frame rails.
        box(f"Glazing_{fi}_{xi}",axisx,Y_FACE-.005,mid,w-.13,.019,h-.14,3)
        box(f"FrameL_{fi}_{xi}",axisx-w/2,Y_DETAIL,mid,.075,.033,h,4)
        box(f"FrameR_{fi}_{xi}",axisx+w/2,Y_DETAIL,mid,.075,.033,h,4)
        box(f"FrameTop_{fi}_{xi}",axisx,Y_DETAIL,mid+h/2,w+.07,.035,.087,4)
        box(f"FrameSill_{fi}_{xi}",axisx,Y_DETAIL,mid-h/2,w+.18,.045,.105,5)
        box(f"Mullion_{fi}_{xi}",axisx,Y_DETAIL,mid,.058,.024,h-.14,4)
        box(f"Transom_{fi}_{xi}",axisx,Y_DETAIL,mid-.08,w-.11,.025,.044,4)
        # Separate limestone lintel courses above each opening.
        box(f"StoneHead_{fi}_{xi}",axisx,Y_DETAIL,mid+h/2+.13,w+.22,.037,.20,5)

# Tiered projecting balconies: thin stone slabs and actual metal guards.
# Geometry remains within the measured source width and height.
for bi, z in enumerate((4.66, 8.16, 11.66)):
    box(f"StoneBalconySlab_{bi}",CX,Y_DETAIL-.005,z,5.64,.046,.16,5)
    # Iron guard across balcony; no photo texture or plane.
    railz=z+1.04
    bar(f"GuardTop_{bi}",-2.72,Y_DETAIL-.01,railz,2.76,Y_DETAIL-.01,railz,.036,2)
    bar(f"GuardLow_{bi}",-2.72,Y_DETAIL-.01,z+.18,2.76,Y_DETAIL-.01,z+.18,.025,2)
    for ri, rx in enumerate(np.linspace(-2.7, 2.74, 19)):
        bar(f"GuardPicket_{bi}_{ri}",rx,Y_DETAIL-.01,z+.18,rx,Y_DETAIL-.01,railz,.018,2)

# Ground floor limestone/plinth and garage, plus adjacent pedestrian entry.
box("Stone_GaragePlinthL",X0+.17,Y_DETAIL,2.26,.31,.039,3.48,5)
box("Stone_GaragePlinthR",X1-.18,Y_DETAIL,2.26,.31,.039,3.48,5)
box("Stone_GroundLintel",CX,Y_DETAIL,3.78,WIDTH-.08,.05,.33,5)
box("GarageDarkPanel",1.55,Y_FACE-.012,2.21,3.10,.028,2.76,2)
for k in range(5):
    box(f"GaragePanelLine_{k}",1.55,Y_DETAIL,1.00+k*.53,3.10,.023,.037,4)
box("GarageStonePier",-.22,Y_DETAIL,2.28,.43,.054,3.12,5)
box("EntryDarkDoor",-2.11,Y_FACE-.011,2.16,1.35,.027,2.89,4)
box("EntryGlassTop",-2.11,Y_DETAIL,2.76,1.01,.025,.96,3)
box("EntryStoneJambL",-2.81,Y_DETAIL,2.21,.20,.044,3.07,5)
box("EntryStoneJambR",-1.41,Y_DETAIL,2.21,.20,.044,3.07,5)
box("EntryStoneHead",-2.11,Y_DETAIL,3.79,1.70,.041,.22,5)
for i, z in enumerate((.32,.57,.82)):
    box(f"GarageApron_StoneBand_{i}",CX,Y_DETAIL,z,WIDTH-.10,.019,.08,5)

# Final GLB geometry uses only source + physical detail, no images.
for slot in range(6):
    if GEOMETRIES[slot]:
        combined = trimesh.util.concatenate(GEOMETRIES[slot])
        slot_names = (
            "Slot_0_wall_red_brick",
            "Slot_1_roof_measured",
            "Slot_2_metal_iron_rails",
            "Slot_3_glass_smoked",
            "Slot_4_frame_dark_bronze",
            "Slot_5_trim_limestone",
        )
        rgba = MAT[slot][1]
        pbr = trimesh.visual.material.PBRMaterial(
            name=slot_names[slot],
            baseColorFactor=rgba,
            metallicFactor=0.35 if slot == 2 else 0.05 if slot == 4 else 0.0,
            roughnessFactor=0.28 if slot == 3 else 0.55 if slot in (2, 4) else 0.86,
            alphaMode="BLEND" if slot == 3 else "OPAQUE",
            doubleSided=True,
        )
        # A GLB primitive's material index comes from TextureVisuals; vertex
        # colors and six node names alone produce one Unreal material slot.
        combined.visual = trimesh.visual.TextureVisuals(material=pbr)
        scene.add_geometry(combined, geom_name=MAT[slot][0], node_name=MAT[slot][0])
dest=OUT/"1438_N_Wieland_NDF_786720_RedBrickStone_R03.glb"
glb=scene.export(file_type="glb")
dest.write_bytes(glb)

report={
    "file":str(dest),"bytes":len(glb),"original_county_objectid":786720,
    "city_2025_building_id":309734,
    "source_mesh_json":str(SRC),
    "original_ue_actor":"/Game/Wieland1529/Surroundings/L_Nearby_Detail.L_Nearby_Detail:PersistentLevel.StaticMeshActor_1091",
    "original_ue_asset":"/Game/Wieland1529/Surroundings/NearbyDetail/Facades/NDF_786720.NDF_786720",
    "pivot_cm":PIVOT,"actor_translation_cm":PIVOT,
    "actor_rotation_deg":[0,0,0],"actor_scale":[1,1,1],
    "gltf_axis_conversion":"UE (X,Y,Z) cm -> GLB (X,Z,-Y) meters; importer converts Y-up, right hand to UE Z-up left hand",
    "ue_source_bbox_min_cm":(MIN*100).round(4).tolist(),
    "ue_source_bbox_max_cm":(MAX*100).round(4).tolist(),
    "source_top_cm":round(ZTOP*100,3),
    "measured_footprint_preserved":"Native nonfront walls, native roof and massing unchanged; facade elements inside original street face; no changed roof top",
    "source_triangles":len(TRIS),"old_facade_triangles_replaced":removed,
    "six_material_slot_semantics":[x[0] for x in MAT],
    "glb_geometry_nodes":len(scene.geometry),
    "observed_façade":"Red brick; stone-tiered courses and heads; 3 axes and 3 upper window tiers, dark frames, balcony slabs with metal pickets, ground-floor garage and entry",
    "source_photo":"research/wieland_south/images/1438_N_Wieland_atproperties_e1edc9a198.jpg (read-only observational reference; no image included)",
    "source_photo_capture_date":"UNKNOWN",
    "import_instruction":"Import GLB as a static mesh, metres with 100 cm/m applied by UE glTF importer. Place at the original actor location [14775.28,3076.65,-38.43] cm with rotation zero and scale one; replace only NDF_786720 copy, preserve source asset. Use six ordered material semantics.",
}
(OUT/"1438_N_Wieland_R03_import_receipt.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print(json.dumps({k:report[k] for k in ("file","bytes","original_ue_actor","original_ue_asset","pivot_cm","source_top_cm","source_triangles","old_facade_triangles_replaced","six_material_slot_semantics")},indent=2))
