"""Read-only independent DIAG01 source / three saved derivative native inspection.

Blender 5.3: --background --factory-startup --disable-autoexec --python SCRIPT
Do not call save, render or mutate source objects. Report JSON only in own folder.
"""
import bpy
import hashlib
import json
import runpy
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK = HERE.parents[1]
REPO = HERE.parents[3]
SRC = REPO / "output/wieland_bathroom_continuation_20261122/native/delivery/models/Wieland-North-Bathrooms-r01.blend"
SOUTH = SRC.with_name("Wieland-South-Bathrooms-r01.blend")
BASE = TASK / "agents/visualization/evidence/r01/North-native-baseline.json"
FIX = TASK / "agents/visualization/evidence/r01/fixture-locks.json"
CAM = TASK / "agents/visualization/evidence/r01/camera-parity-manifest.json"
SIGN = REPO / "output/wieland_bathroom_continuation_20261122/native/native_signatures.py"
DERIV = TASK / "agents/xhigh_visualization_replacement/derivatives/DIAG01"
OUT = HERE / "DIAG01_INDEPENDENT_NATIVE_READBACK.json"
SHOWER = "Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Parametric_17830__1__2_3"
WET = {404:4,405:4,406:3,407:3,708:5,709:5}
ORPHANS = {"Tree_English_Oak_Forest_01_B","Tree_English_Oak_Forest_01_C",
           "Tree_Ginkgo_01_A","Tree_Ginkgo_01_B","Tree_Ginkgo_01_C",
           "Tree_Norway_Maple_Forest_01_A","Tree_Norway_Maple_Forest_01_B",
           "Tree_Norway_Maple_Forest_01_C","Tree_Silver_Birch_01_B"}
SHA_SRC = "76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d"
SHA_SOUTH = "fb92a759e20db449eca066be59c1e17d97fc50d450e2b5e1e934de5594831864"
VARIANTS = {
 "EMERALD": ("CURRENT-Emerald",(63,65,34),"ebdf831fa861d26eca92765fcc09132859d6f252e560bfe148f4bd0d34505977"),
 "SAGE": ("R04A-Sage",(101,123,110),"fec74e93733c79a6828a183f16d8aa1e08169ace87ef0f613b0837158c10d1e8"),
 "CAPRI": ("R04B-Capri",(234,229,226),"51d30c97cb8b7238f4072b751177cdb3f1fe2a89c0c8650191d2f6c5a92c945a")}

def require(ok, label):
    if not ok: raise AssertionError(label)

def sha(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(8*1024*1024),b""):h.update(b)
    return h.hexdigest()

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def property_rna(obj, scalar):
    return {p.identifier: ({"name":getattr(v,"name",None),"type":type(v).__name__} if v else None)
            if p.type=="POINTER" else scalar(v)
            for p in obj.bl_rna.properties if p.identifier!="rna_type" and not p.is_readonly
            and p.type!="COLLECTION" for v in [getattr(obj,p.identifier)]}

def channel(v):
    x=v/255
    return x/12.92 if x <= 0.04045 else ((x+0.055)/1.055)**2.4

def material_fingerprint(sig, omit):
    return sig["digest"]({
        "materials":[{"name":m.name,"color":list(m.diffuse_color),"graph":sig["graph"](m.node_tree),
                      "properties":{k:sig["scalar"](m[k]) for k in m.keys()}}
                     for m in sorted(bpy.data.materials,key=lambda x:x.name) if m.name != omit],
        "groups":[[n.name,sig["graph"](n)] for n in sorted(bpy.data.node_groups,key=lambda x:x.name)],
        "worlds":[[w.name,sig["graph"](w.node_tree)] for w in sorted(bpy.data.worlds,key=lambda x:x.name)]
    })

def extra_geometry_fingerprint():
    """Second, independently defined geometry audit for mesh loops, edges, normals and attrs."""
    h=hashlib.sha256()
    for m in sorted({o.data for o in bpy.context.scene.objects if o.type=="MESH"},key=lambda x:x.name):
        h.update(m.name.encode())
        h.update(str((len(m.vertices),len(m.edges),len(m.loops),len(m.polygons))).encode())
        for poly in m.polygons:
            h.update(str((poly.index,tuple(poly.vertices),tuple(poly.loop_indices),
                          tuple(round(float(n),7) for n in poly.normal),
                          poly.use_smooth)).encode())
        for edge in m.edges:
            h.update(str((edge.index,tuple(edge.vertices),edge.use_seam,
                          getattr(edge,"use_edge_sharp",None))).encode())
        for attr in m.attributes:
            h.update(str((attr.name,attr.domain,attr.data_type,len(attr.data))).encode())
    return h.hexdigest()

def inspect(variant, baseline, fixtures, manifest, sig, original_extra):
    name,color,_ = VARIANTS[variant]
    proxy = "DIAG01 ONLY | NONRELEASE FLAT "+name+" | photo color"
    scene=bpy.context.scene
    states=sig["object_states"]()
    expected=baseline["objectStates"]
    require(set(states)==set(expected) and len(states)==5059,"scene object names/count")
    for obname in states:
        state=states[obname]
        target=expected[obname]
        if obname==SHOWER:
            for slot in (3,4,5):
                require(state["materials"][slot]==proxy,"shower wet material slot "+str(slot))
                state["materials"][slot]=target["materials"][slot]
        require(state==target,"object state mismatch: "+obname)
    actual_data={o.name for o in bpy.data.objects}
    sceneset={o.name for o in scene.objects}
    require(len(actual_data)==5068 and actual_data-sceneset==ORPHANS,"data-only nine orphan trees")
    require(len([o for o in scene.objects if o.type=="CAMERA"])==49,"49 scene cameras")
    require(len([o for o in scene.objects if o.type=="LIGHT"])==141,"141 scene lights")
    for nm,expect in baseline["cameras"].items():
        o=scene.objects[nm]
        require(max(abs(float(o.matrix_world[r][c])-float(expect["matrix"][r][c]))
                    for r in range(4) for c in range(4))<1e-6,"camera world matrix "+nm)
        require(property_rna(o.data,sig["scalar"])==expect["settings"],"camera data "+nm)
        require(property_rna(o.data.dof,sig["scalar"])==expect["dof"],"camera DOF "+nm)
    for nm,expect in baseline["lights"].items():
        o=scene.objects[nm]
        require(max(abs(float(o.matrix_world[r][c])-float(expect["matrix"][r][c]))
                    for r in range(4) for c in range(4))<1e-6,"light matrix "+nm)
        require(property_rna(o.data,sig["scalar"])==expect["settings"],"light data "+nm)
        require(sig["graph"](o.data.node_tree)==expect["graph"],"light nodes "+nm)
    count=0
    require(fixtures["North"]["assemblyCount"]==46,"46 fixture assemblies")
    for ass in fixtures["North"]["assemblies"]:
        for obj,lock in ass["expectedObjects"].items():
            require(states[obj]==lock,"fixture state "+obj)
            count+=1
    require(count>=210,"fixture object refs")
    require(len(manifest["views"])==28 and
            sum(bool(v["framingOverride"]) for v in manifest["views"])==6,"28 view/six override manifest")
    require(sig["geometry_digest"]()==baseline["summary"]["geometryUvCurveFingerprint"],
            "source polygon/vertex/UV/curve fingerprint")
    require(extra_geometry_fingerprint()==original_extra,
            "independent edge/loop/normal/attribute structure fingerprint")
    require(material_fingerprint(sig,proxy)==baseline["summary"]["materialGraphFingerprint"],
            "original protected material/node/world graph fingerprint")
    require(set(m.name for m in bpy.data.materials)==set(baseline["materials"])|{proxy},
            "material inventory exactly one new proxy")
    require(set(i.name for i in bpy.data.images)=={i["name"] for i in baseline["images"]},
            "image inventory")
    packed=0
    for record in baseline["images"]:
        im=bpy.data.images[record["name"]]
        ps=[p.packed_file for p in im.packed_files] if hasattr(im,"packed_files") else []
        if not ps and im.packed_file: ps=[im.packed_file]
        require(len(ps)==len(record["packed"]),"packed resources "+im.name)
        for p,old in zip(ps,record["packed"]):
            require(p.size==old["bytes"] and hashlib.sha256(p.data).hexdigest()==old["sha256"],
                    "packed source bytes "+im.name)
            packed+=1
    ob=scene.objects[SHOWER]
    require(len(ob.data.polygons)==949 and len(ob.material_slots)==6,"shower topology/slot")
    require({404,405}.isdisjoint({406,407}) and
            {404,405}.isdisjoint({708,709}) and
            {406,407}.isdisjoint({708,709}),"pairwise wet groups disjoint")
    before_materials=baseline["objectStates"][SHOWER]["materials"]
    require([p.material_index for p in ob.data.polygons].count(3)==2 and
            [p.material_index for p in ob.data.polygons].count(4)==2 and
            [p.material_index for p in ob.data.polygons].count(5)==2,"two polygons per wet slot")
    for idx,p in enumerate(ob.data.polygons):
        if idx in WET: require(p.material_index==WET[idx],"six face index/slot "+str(idx))
        else: require(p.material_index not in (3,4,5),"non-target polygon wet assignment "+str(idx))
    for slot in (0,1,2):
        require(ob.material_slots[slot].link==("OBJECT" if slot==2 else "DATA"),
                "original protected glass/fixture slot link "+str(slot))
        require(ob.material_slots[slot].material.name==before_materials[slot],
                "protected visible glass/fixture slot "+str(slot))
    for slot,old in [(3,"Interior finish study | Tones Emerald on visible shower liner"),
                     (4,"Interior finish study | Tones Emerald on visible shower liner.001"),
                     (5,"Interior finish study | Tones Emerald on visible shower liner.002")]:
        require(ob.data.materials[slot].name==old,"original underlying Emerald datablock "+str(slot))
        require(ob.material_slots[slot].link=="OBJECT" and ob.material_slots[slot].material.name==proxy,
                "new isolated object-level proxy "+str(slot))
    mat=bpy.data.materials[proxy]
    require(len(mat.node_tree.nodes)==2 and len(mat.node_tree.links)==1,"two nodes and one link")
    require(sorted(n.bl_idname for n in mat.node_tree.nodes)==
            ["ShaderNodeBsdfDiffuse","ShaderNodeOutputMaterial"],"proxy Diffuse BSDF only")
    diffuse=next(n for n in mat.node_tree.nodes if n.bl_idname=="ShaderNodeBsdfDiffuse")
    require(all(abs(diffuse.inputs["Color"].default_value[k]-channel(color[k]))<1e-6 for k in range(3)),
            "proxy color scene-linear")
    require(abs(diffuse.inputs["Roughness"].default_value)<1e-6,"proxy roughness")
    return {"status":"PASS_NATIVE_INTEGRITY_SCOPE_ONLY","scene_objects":len(sceneset),
            "all_data_objects":len(actual_data),"orphan_objects":sorted(ORPHANS),
            "cameras":49,"lights":141,"fixture_assemblies":46,"fixture_object_refs":count,
            "geometry_uv_curve_sha":sig["geometry_digest"](),
            "edge_loop_normal_attribute_structure_sha":original_extra,
            "protected_material_world_sha":material_fingerprint(sig,proxy),
            "packed_images":len(bpy.data.images),"packed_subfiles":packed,
            "wet_polygons":sorted(WET),"source_material_slots_preserved":list(range(6)),
            "effective_changed_slots":[3,4,5],"selected_views":28,"r02_overrides":6}

def main():
    require(bpy.app.version[:2]==(5,3),"Blender 5.3 required")
    require("--factory-startup" in sys.argv and "--disable-autoexec" in sys.argv,"safe startup flags")
    baseline, fixtures, manifest=read(BASE),read(FIX),read(CAM)
    sig=runpy.run_path(str(SIGN))
    require(sha(SRC)==SHA_SRC and sha(SOUTH)==SHA_SOUTH,"original SHA before")
    require(baseline["summary"]["sourceSha256"]==SHA_SRC,"baseline source identity")
    require(sha(CAM)=="fd1eff5d40dd17a291d9f5bdcd7156fd8e64393c1802b1988d404ceaa7ba4ca6","manifest SHA")
    require(sha(FIX)=="16d63cce18e50dc07bfba158326add098f24d8a8d06659f6d81c7e1bab5836ff","fixtures SHA")
    bpy.ops.wm.open_mainfile(filepath=str(SRC),load_ui=False)
    original_extra=extra_geometry_fingerprint()
    original_scene=sig["object_states"]()
    require(set(original_scene)==set(baseline["objectStates"]),"source object identity")
    require(sig["geometry_digest"]()==baseline["summary"]["geometryUvCurveFingerprint"],"baseline geometric fingerprint")
    result={"status":"RUNNING","blender_version":bpy.app.version_string,
            "source_sha_before":SHA_SRC,"south_sha_before":SHA_SOUTH,
            "baseline_extra_structure_sha":original_extra,"variants":{}}
    for variant,(short,color,expected_sha) in VARIANTS.items():
        file=DERIV/("Wieland-North-N3-"+short+"Wet3Planes-FLAT_COLOR-NONRELEASE-DIAG01-v001.blend")
        actual_sha=sha(file)
        require(actual_sha==expected_sha,"candidate SHA mismatch "+variant)
        print("INDEPENDENT_OPEN_START "+variant,flush=True)
        bpy.ops.wm.open_mainfile(filepath=str(file),load_ui=False)
        item=inspect(variant,baseline,fixtures,manifest,sig,original_extra)
        item.update({"file":str(file),"bytes":file.stat().st_size,"sha256":actual_sha})
        result["variants"][variant]=item
        print("INDEPENDENT_OPEN_PASS "+variant,flush=True)
    result["source_sha_after"]=sha(SRC)
    result["south_sha_after"]=sha(SOUTH)
    require(result["source_sha_after"]==SHA_SRC and result["south_sha_after"]==SHA_SOUTH,
            "source hash changed after readback")
    result["status"]="PASS_THREE_DERIVATIVES_NATIVE_INTEGRITY_ONLY"
    OUT.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print("INDEPENDENT_RESULT "+str(OUT),flush=True)

if __name__=="__main__":
    try: main()
    except Exception as e:
        print("INDEPENDENT_FAIL "+str(e),flush=True)
        traceback.print_exc()
        raise SystemExit(2)
