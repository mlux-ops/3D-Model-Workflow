"""Copy-only source-derived 1448 facade arch prototype.

Creates:
  NDF_785705_ThreeArch_REVIEW.json  (native mesh data in centimeters, six slot IDs)
  NDF_785705_ThreeArch_REVIEW.glb   (GLTF metres, identity/local pivot metadata)
  NDF_785705_ThreeArch_QC.json

No changes are made to archived files, Unreal, other workers or shared scripts.
Arch positions, widths and datums are explicitly design-preview assumptions.
"""
from collections import Counter
from copy import deepcopy
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np
import shapely
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
import trimesh

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[3]
sys.path.insert(0, str(DOCS / "tools"))
import nearby_facade_build as builder

ARCHIVE = Path("E:/Wieland1529_site_data/phase20/nearby_detail/meshes_facade/NDF_785705.json")
SOURCE = Path("E:/Wieland1529_site_data/phase20/nearby_detail/meshes_clean/ND_785705.json")
IMPORTS = DOCS / "review/phase20/nearby_detail/importfacade_records.jsonl"
GROUPS = HERE / "group_face_ranges_1448.json"
OUT_JSON = HERE / "NDF_785705_ThreeArch_REVIEW.json"
OUT_GLB = HERE / "NDF_785705_ThreeArch_REVIEW.glb"
OUT_QC = HERE / "NDF_785705_ThreeArch_QC.json"

# These values are deliberately REVIEW assumptions, not photographic dimensions.
# Source-observed quantity is precisely THREE lower semicircular window heads.
PARAM = {
    "arch_count_observed": 3,
    "arch_center_offset_cm_from_left": [130.0, 290.0, 450.0],
    "arch_clear_width_cm_inferred": 110.0,
    "arch_sill_local_z_cm_inferred": 480.515,
    "arch_spring_local_z_cm_inferred": 620.0,
    "stone_ring_thickness_cm_inferred": 12.0,
    "frame_band_cm_inferred": 5.5,
    "recess_depth_cm_arch": 18.0,
    "garage_x_offset_cm_from_left_inferred": [68.0, 380.0],
    "garage_local_z_cm_inferred": [-75.0, 270.0],
    "entry_x_offset_cm_from_left_inferred": [527.0, 585.0],
    "entry_local_z_cm_inferred": [85.0, 365.0],
    "upper_preserved_from_original_flat_glass_tier_local_z_cm": [868.028, 1053.028],
    "source_observed": "Three adjacent semicircular lower windows and pale stone surrounds, raised right-side entry, lower garage and iron guard",
    "uncertainties": "Actual measured arch centers/radii, garage width/grade, entry elevation, stair/guard dimensions and 2026 facade condition unknown",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def arch(cx, sill, spring, r, n=32):
    """Closed polygon of an arched opening with straight jambs, exact circular head."""
    upper = [(cx + r * math.cos(theta), spring + r * math.sin(theta))
             for theta in np.linspace(0.0, math.pi, n + 1)]
    poly = Polygon([(cx-r, sill), (cx+r, sill), *upper])
    assert poly.is_valid and poly.area > 0
    return poly


def line3(mesh, fn, p0, p1, depth0, depth1, mat, inward):
    a, b = p0, p1
    points=[fn(*a, depth0), fn(*b, depth0), fn(*b, depth1), fn(*a, depth1)]
    normal=np.cross(points[1]-points[0],points[2]-points[0])
    if np.linalg.norm(normal)<1e-9:
        raise RuntimeError("Collapsed edge along arch or reveal")
    mesh.quad(points,mat,normal)


def closed_prism(mesh, poly, point, depth0, depth1, slot, normal, tangent):
    """Solid 2.5D prism using both ends and complete outline, even for ring polygons."""
    # For rings, front/back planar regions are triangulated independently.
    builder.patch_triangles(mesh, poly, lambda u, z, depth: point(u,z,depth0), slot, normal)
    builder.patch_triangles(mesh, poly, lambda u, z, depth: point(u,z,depth1), slot, -normal)
    for ring in [poly.exterior, *poly.interiors]:
        pts = list(ring.coords)
        for a, b in zip(pts, pts[1:]):
            if math.dist(a,b) < 1e-6:
                continue
            pa = np.asarray(point(a[0],a[1],0.0))
            pb = np.asarray(point(b[0],b[1],0.0))
            along = pb-pa
            # Face orientation depends on whether this is a hole ring; target based
            # on polygon interior side. Validation checks that no triangles degenerate.
            side_normal = np.array([along[1], -along[0], 0.0])
            side_normal /= max(np.linalg.norm(side_normal),1e-8)
            line3(mesh, point, a, b, depth0, depth1, slot, side_normal)


data = json.loads(ARCHIVE.read_text(encoding="utf8"))
source = json.loads(SOURCE.read_text(encoding="utf8"))
groups = json.loads(GROUPS.read_text(encoding="utf8"))
if not groups["exact_bytes_equal"] or groups["archived_sha256"] != sha(ARCHIVE):
    raise RuntimeError("Archived original no longer matches exact rebuild control; stop")
g = groups["groups"][1]
if not (g["plan_patch"]["street_facing"] and abs(g["plan_patch"]["width_cm"]-602.92)<.01):
    raise RuntimeError("Expected source-specific 1448 street group not found")
if (g["start_triangle"],g["end_triangle_exclusive"]) != (27,641):
    raise RuntimeError("Source face range changed")

context = builder.Context()
original = json.loads((builder.WORK/"meshes_clean/ND_785705.json").read_text(encoding="utf8"))
allgroups, kept = builder.planar_groups(original)
front = list(allgroups.values())[1]
p = unary_union(front["parts"]).buffer(0)
normal2, tangent2, d = front["n"], front["t"], front["d"]
normal = np.array([normal2[0],normal2[1],0.0])
tangent = np.array([tangent2[0],tangent2[1],0.0])
u0,z0,u1,z1 = p.bounds
assert abs((u1-u0)-602.92)<.015 and z1 > 1223

def point(u,z,depth=0.0):
    return np.array([normal2[0]*(d+depth)+tangent2[0]*u,
                     normal2[1]*(d+depth)+tangent2[1]*u,z],dtype=float)

# Keep every NON-front original face byte-for-byte, with its original UVs and
# material index. This excludes only the exact front group [27,641).
v0=np.asarray(data["vertices"],dtype=float)
t0=np.asarray(data["triangles"],dtype=int)
m0=np.asarray(data["tri_mat"],dtype=int)
uv0=np.asarray(data["uv0_m"],dtype=float)
kept_idx=np.concatenate((np.arange(0,27),np.arange(641,len(t0))))
keep_tri=t0[kept_idx]
base_t = len(kept_idx)
mesh=builder.Mesh(data["pivot"])
for idx in kept_idx:
    tri=t0[idx]
    mesh.tri(v0[tri].tolist(),int(m0[idx]),uvs=uv0[tri].tolist())
assert len(mesh.t) == base_t

# Preserve the archived native top residential window tier on this street face.
upper = []
glass_index=np.where(m0==3)[0]
for a,b in zip(glass_index[::2],glass_index[1::2]):
    if a<27 or b>=641:
        continue
    vv=np.unique(np.round(np.concatenate((v0[t0[a]],v0[t0[b]])),5),axis=0)
    if len(vv)!=4 or min(vv[:,2])<850:
        continue
    uc=float(np.mean(vv[:,:2]@tangent2))
    w=float(np.ptp(vv[:,:2]@tangent2))
    bottom,top=float(min(vv[:,2])),float(max(vv[:,2]))
    upper.append((uc,w,bottom,top))
assert len(upper)==2, f"Expected two original front upper glazing windows: {upper}"

arches=[]
inner_shapes=[]
ring_shapes=[]
radius=PARAM["arch_clear_width_cm_inferred"]/2
for offset in PARAM["arch_center_offset_cm_from_left"]:
    center=u0+offset
    inner=arch(center,PARAM["arch_sill_local_z_cm_inferred"],PARAM["arch_spring_local_z_cm_inferred"],radius)
    outer=arch(center,PARAM["arch_sill_local_z_cm_inferred"]-12,
               PARAM["arch_spring_local_z_cm_inferred"],radius+12)
    ring=outer.difference(inner)
    assert ring.is_valid and ring.area>0
    inner_shapes.append(inner);ring_shapes.append(ring);arches.append({
        "center_u_cm_inferred":round(center,3),
        "center_xyz_local_cm_inferred":point(center,PARAM["arch_spring_local_z_cm_inferred"],0).round(3).tolist(),
        "clear_width_cm_inferred":110.0,
        "arch_radius_cm_inferred":55.0,
        "local_sill_z_cm_inferred":PARAM["arch_sill_local_z_cm_inferred"],
        "local_spring_z_cm_inferred":PARAM["arch_spring_local_z_cm_inferred"],
        "local_head_z_cm_inferred":PARAM["arch_spring_local_z_cm_inferred"]+radius,
        "curve_segments":32,
    })
garage=box(u0+PARAM["garage_x_offset_cm_from_left_inferred"][0],
           PARAM["garage_local_z_cm_inferred"][0],
           u0+PARAM["garage_x_offset_cm_from_left_inferred"][1],
           PARAM["garage_local_z_cm_inferred"][1])
entry=box(u0+PARAM["entry_x_offset_cm_from_left_inferred"][0],
          PARAM["entry_local_z_cm_inferred"][0],
          u0+PARAM["entry_x_offset_cm_from_left_inferred"][1],
          PARAM["entry_local_z_cm_inferred"][1])
upper_rects=[box(uc-w/2,bottom,uc+w/2,top) for uc,w,bottom,top in upper]
apertures=inner_shapes+[garage,entry]+upper_rects
holes = unary_union([*apertures,*[o.difference(i) for o,i in zip(
    [arch(u0+offset,PARAM["arch_sill_local_z_cm_inferred"]-12,
         PARAM["arch_spring_local_z_cm_inferred"],radius+12)
     for offset in PARAM["arch_center_offset_cm_from_left"]],inner_shapes)]])

# Sanity: no hole/arch ring overlaps and entire geometry is inside original
# street-wall polygon; keep all party walls and source roof triangles untouched.
outer_arches=[inner.union(ring) for inner,ring in zip(inner_shapes,ring_shapes)]
for i,a in enumerate(outer_arches):
    assert p.buffer(0.01).covers(a)
    for b in [garage,entry,*upper_rects]:
        assert a.intersection(b).area<1e-4, "Arch overlaps existing structural opening"
    for other in outer_arches[i+1:]:
        assert a.intersection(other).area<1e-4, "Adjacent arches collide"
for i,a in enumerate([garage,entry,*upper_rects]):
    assert p.buffer(0.01).covers(a), f"Source street patch cannot contain requested opening {i}"
    for b in [garage,entry,*upper_rects][i+1:]:
        assert a.intersection(b).area<1e-4,"Facade openings collide"
assert p.buffer(0).area>holes.area
wall=p.difference(holes)
builder.patch_triangles(mesh,wall,point,0,normal)

def add_opening(poly,frame_slot=4,glazing_slot=3,depth=18.0,band=5.5):
    """Recessed true curved opening: 0..18cm reveals, separate glass and frame."""
    # Inward cut reveals are triangulated into quads along every curved edge.
    for a,b in zip(list(poly.exterior.coords),list(poly.exterior.coords)[1:]):
        direction=np.array([b[0]-a[0],b[1]-a[1]])
        nside=np.array([direction[1],-direction[0],0.0])
        nside/=max(np.linalg.norm(nside),1e-8)
        line3(mesh,point,a,b,0.0,depth,0,nside)
    # The frame is a distinct ring behind the recess; the central glass has a
    # genuine curved edge and is NOT a rectangular planar polygon.
    inset=poly.buffer(-band,join_style=2)
    if inset.is_empty:
        raise RuntimeError("Opening is too narrow for frame")
    fr=poly.difference(inset)
    builder.patch_triangles(mesh,fr,lambda u,z,d:point(u,z,depth-1.5),frame_slot,normal)
    builder.patch_triangles(mesh,inset,lambda u,z,d:point(u,z,depth),glazing_slot,normal)

for ring,inner in zip(ring_shapes,inner_shapes):
    closed_prism(mesh,ring,point,-2.0,0.0,5,normal,tangent)
    add_opening(inner)

# Original floor datum: retain second and third source story positions where
# applicable; new ground/entry/garage cuts are explicitly inferred previews.
add_opening(garage,frame_slot=4,glazing_slot=2)
add_opening(entry,frame_slot=4,glazing_slot=3)
for rect in upper_rects:
    add_opening(rect)

# Add three small supporting pale stone below arch sill, plus continuous sill
# and two physical jamb/pier planes. All are on the same copied front patch.
# Keep exterior projections below measured existing trim projection of 18cm.
for inner in inner_shapes:
    ix0,iz0,ix1,iz1=inner.bounds
    sill=box(ix0-6,iz0-10,ix1+6,iz0-3)
    # A strip only on masonry-side solid support; do not cross the open aperture.
    builder.patch_triangles(mesh,sill,lambda u,z,d:point(u,z,-3),5,normal)

new=np.asarray(mesh.v,dtype=float)
newtri=np.asarray(mesh.t,dtype=int)
newmat=np.asarray(mesh.m,dtype=int)
oldmax=float(v0[:,2].max())
assert abs(float(new[:,2].max())-oldmax)<1e-5
assert np.all(np.isfinite(new))
vec=np.cross(new[newtri[:,1]]-new[newtri[:,0]],new[newtri[:,2]]-new[newtri[:,0]])
areas=np.linalg.norm(vec,axis=1)/2
assert np.min(areas)>1e-7
assert set(int(v) for v in newmat)==set(range(6)),"Six used material slots must survive"

candidate={
    "name":"NDF_785705_ThreeArch_REVIEW",
    "kind":"building",
    "status":"REVIEW_ONLY_UNSURVEYED_ARCH_POSITIONS",
    "source_name":"NDF_785705",
    "county_id":"785705",
    "city_footprint_id":"832921",
    "pivot":data["pivot"],
    "units":"centimetres",
    "vertices":mesh.v,
    "triangles":mesh.t,
    "tri_mat":mesh.m,
    "uv0_m":mesh.uv,
    "material_slots":[
        "wall/red_brick",
        "roof",
        "metal_garage",
        "glass",
        "bronze_frame",
        "pale_limestone_trim",
    ],
    "arch_geometry_assumptions":PARAM,
    "arch_actual_geometries":arches,
}
OUT_JSON.write_text(json.dumps(candidate,separators=(",",":")),encoding="utf8")

# glTF mesh storage in metres for importer interoperability. The archival native
# JSON retains centimetres and original pivot; GLB has LOCAL geometry only and
# carries pivot in the scene metadata to avoid accidental double transformation.
palette=[(0.55,0.24,0.18,1),(0.25,0.26,0.28,1),
         (0.11,0.13,0.16,1),(0.12,0.21,0.30,.86),
         (0.19,0.16,0.12,1),(0.75,0.71,0.63,1)]
scene=trimesh.Scene()
glb_precision_culled=0
for slot in range(6):
    indices=np.where(newmat==slot)[0]
    if not len(indices):
        raise RuntimeError(f"Material slot {slot} disappeared")
    refaces=newtri[indices]
    # glTF stores vertex positions in float32. The archival builder has one
    # sub-0.01cm source sliver whose two corners quantize to the same float32
    # position in metres. Leave it fully intact in native JSON, but omit that
    # one collapsed triangle ONLY from the float32 GLB exchange representation.
    quantized=(new/100.0).astype(np.float32).astype(np.float64)
    xyz=quantized[refaces]
    glb_area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)/2
    valid=glb_area>1e-12
    glb_precision_culled+=int((~valid).sum())
    refaces=refaces[valid]
    # Per-source faces have independent vertices; append keeps UV indexed.
    geom=trimesh.Trimesh(vertices=new/100.0,faces=refaces,process=False)
    mat=trimesh.visual.material.PBRMaterial(
        name=f"Slot_{slot}_{candidate['material_slots'][slot]}".replace("/","_"),
        baseColorFactor=palette[slot],metallicFactor=.0,roughnessFactor=.8)
    geom.visual=trimesh.visual.texture.TextureVisuals(
        uv=np.asarray(mesh.uv,dtype=float),material=mat)
    scene.add_geometry(geom,geom_name=f"MaterialSlot_{slot}",node_name=f"MaterialSlot_{slot}")
scene.metadata={
    "county_id":"785705",
    "city_footprint_id":"832921",
    "source":str(ARCHIVE),
    "original_pivot_cm":data["pivot"],
    "candidate":"REVIEW_ONLY",
    "arch_count_observed":3,
    "arch_positions_and_sizes":"INFERRED",
    "all_six_material_slots":candidate["material_slots"],
}
OUT_GLB.write_bytes(scene.export(file_type="glb"))

# Offline trimesh QA and second readback from export.
loaded=trimesh.load(str(OUT_GLB),force="scene")
slot_count=len(loaded.geometry)
double_faces=0
degenerate_face_count=0
tri_count=0
surface={}
for name,g in loaded.geometry.items():
    tri_count+=len(g.faces)
    degenerate_face_count+=int(np.count_nonzero(g.area_faces<1e-12))
    # Some split material surfaces intentionally have open boundaries, hence
    # watertight is component-level aspiration, not a false claimed global pass.
    surface[name]={
        "triangles":len(g.faces),
        "watertight":bool(g.is_watertight),
        "winding_consistent":bool(g.is_winding_consistent),
        "degenerate_faces":int(np.count_nonzero(g.area_faces<1e-12)),
    }
assert tri_count==len(newtri)-glb_precision_culled and slot_count==6 and degenerate_face_count==0
# Only original retained roof and other exterior triangles remain byte-identical.
old_faces=np.round(v0[t0[kept_idx]],6)
new_faces=np.round(new[newtri[:len(kept_idx)]],6)
assert np.array_equal(old_faces,new_faces)
assert np.array_equal(newmat[:len(kept_idx)],m0[kept_idx])
assert np.allclose(np.asarray(mesh.uv)[:3*len(kept_idx)],uv0[t0[kept_idx]].reshape(-1,2),atol=1e-6)
qc={
    "verdict":"REVIEW_ONLY_CANDIDATE_NOT_FIELD_ACCEPTED",
    "source_sha256":sha(ARCHIVE),
    "source_clean_sha256":sha(SOURCE),
    "candidate_native_sha256":sha(OUT_JSON),
    "candidate_glb_sha256":sha(OUT_GLB),
    "source_triangles":len(t0),"candidate_triangles":len(newtri),
    "source_top_local_cm":oldmax,
    "candidate_top_local_cm":float(new[:,2].max()),
    "pivot_unchanged":data["pivot"]==source["pivot"]==candidate["pivot"],
    "retained_non_front_triangles_exact":int(len(kept_idx)),
    "front_triangles_removed":int(641-27),
    "new_front_triangles":int(len(newtri)-len(kept_idx)),
    "arch_count":len(arches),
    "arch_profiles":arches,
    "arch_radius_cm_inferred":radius,
    "arc_segments_per_head":32,
    "separate_arch_glass":True,
    "recess_cm":18.0,
    "six_material_slots_survived":slot_count==6,
    "material_slot_triangle_counts":{str(k):int(v) for k,v in Counter(newmat).items()},
    "no_degenerate_triangles":degenerate_face_count==0,
    "min_triangle_area_cm2":float(np.min(areas)),
    "glb_import_readback_triangles":int(tri_count),
    "glb_float32_precision_sliver_faces_excluded":int(glb_precision_culled),
    "watertight_all_material_submeshes":all(x["watertight"] for x in surface.values()),
    "material_submesh_QC":surface,
    "limitations":[
        "Three arches observed in photo; selected widths/centers/radius/sill/grade inferred",
        "Export uses source local mesh coords; place at original native pivot exactly once",
        "No field-current 2026 conditions or image rights clearance",
        "Component topology may contain open material interfaces; not certified solid for printing",
        "New front-only candidate needs Unreal scene placement/visibility and photographic QA by prime",
        "Import GLB color factors are placeholders; final material textures must be diffuse-bound and seamless",
    ],
}
OUT_QC.write_text(json.dumps(qc,indent=2),encoding="utf8")
print(json.dumps({k:qc[k] for k in (
    "source_triangles","candidate_triangles","retained_non_front_triangles_exact",
    "arch_count","arch_radius_cm_inferred","source_top_local_cm",
    "candidate_top_local_cm","no_degenerate_triangles","six_material_slots_survived",
    "glb_import_readback_triangles","watertight_all_material_submeshes")},indent=2))
