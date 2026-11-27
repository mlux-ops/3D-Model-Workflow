"""Read-only original South r01 wall polygon/ray feasibility probe. No saved models or renders."""
import bpy, json, hashlib, sys
from pathlib import Path
from mathutils import Vector

OUT = Path(__file__).resolve().parent / "SOUTH3_JASPER_SOURCE_BOUNDARY_PROBE.json"
HOST = "IFC | IfcWall | 10870528"
FACE_IDS = (133,135,136,139,140,141,142,143,144,145,147,148,199,200)
Y0,Y1 = 16.2015991,17.7229004
Z0,Z1 = 8.5344286,11.3252239
PLANE = -1.225654602

def bounds(coords):
    return [[min(v[i] for v in coords),max(v[i] for v in coords)] for i in range(3)]
def classify(lo,hi,a,b):
    if hi < a or lo > b:return "OUTSIDE"
    if lo >= a and hi <= b:return "INSIDE"
    return "CROSSES"
def compact(ob):
    vertices=[ob.matrix_world @ Vector(v) for v in ob.bound_box]
    return {"name":ob.name,"type":ob.type,"bounds":bounds(vertices)}
def main():
    if not ("--factory-startup" in sys.argv and "--disable-autoexec" in sys.argv):
        raise RuntimeError("Expected protected Blender startup")
    src=bpy.data.filepath
    ob=bpy.context.scene.objects[HOST]
    result={"status":"READ_ONLY_GEOMETRY_AND_RAY_PROBE","source":src,"blender":bpy.app.version_string,
      "room_aabb":{"x":[-3.334,-1.2254],"y":[Y0,Y1],"z":[Z0,Z1]},
      "wall_host":HOST,"host_mesh":ob.data.name,"host_polygon_count":len(ob.data.polygons),
      "host_bounds":compact(ob),"candidate_faces":[],"ray_samples":[],"nearby_objects":[],
      "scene_saved":False,"rendered":False,"materials_changed":False}
    for idx in FACE_IDS:
        p=ob.data.polygons[idx]
        coords=[ob.matrix_world @ ob.data.vertices[k].co for k in p.vertices]
        bb=bounds(coords)
        normal=(ob.matrix_world.to_3x3()@p.normal).normalized()
        result["candidate_faces"].append({"id":idx,"slot":p.material_index,
          "material":ob.material_slots[p.material_index].material.name if ob.material_slots[p.material_index].material else None,
          "vertices": [[float(a) for a in v] for v in coords],
          "bounds":bb,"normal":list(normal),"Y":classify(bb[1][0],bb[1][1],Y0,Y1),
          "Z":classify(bb[2][0],bb[2][1],Z0,Z1)})
    # Ray probes from interior to visible east wall along +X, including neighboring bands
    # and edge/door/vanity conditions. Never hide objects to improve hit.
    depsgraph=bpy.context.evaluated_depsgraph_get()
    for y in (15.95,16.205,16.35,16.55,16.85,17.10,17.42,17.65,17.72,17.85,18.10):
        for z in (8.58,8.95,9.20,9.70,10.40,11.15,11.34):
            origin=Vector((-1.82,y,z))
            success,point,normal,face,hit,matrix=bpy.context.scene.ray_cast(depsgraph,origin,Vector((1,0,0)),distance=1.2)
            result["ray_samples"].append({"origin":list(origin),"hit":bool(success),
              "object":hit.name if hit else None,"face":int(face) if success else None,
              "point":list(point) if success else None,
              "is_target_wall":bool(hit is not None and hit.name==HOST),
              "within_room_y":Y0<=y<=Y1,"within_room_z":Z0<=z<=Z1})
    # Enumerate nearby door, window, vanity, mirror and casing objects by AABB intersection,
    # without assuming object names establish installation roles or mounted clearances.
    for x in bpy.context.scene.objects:
        nm=x.name.lower()
        if not any(k in nm for k in ("door","window","mirror","countertop","vanity","casework")):continue
        if x.type not in ("MESH","CURVE","EMPTY"):continue
        try: bb=compact(x)["bounds"]
        except Exception: continue
        if bb[0][1] < -3.6 or bb[0][0] > -0.8 or bb[1][1] < 15.9 or bb[1][0] > 18.1 or bb[2][1] < 8.0 or bb[2][0] > 11.8:continue
        result["nearby_objects"].append({"name":x.name,"type":x.type,"bounds":bb})
    result["counts"]={"candidate_count":len(result["candidate_faces"]),
      "fully_inside_room_aabb":sum(f["Y"]=="INSIDE" and f["Z"]=="INSIDE" for f in result["candidate_faces"]),
      "any_y_crossing":sum(f["Y"]=="CROSSES" for f in result["candidate_faces"]),
      "any_z_crossing":sum(f["Z"]=="CROSSES" for f in result["candidate_faces"]),
      "target_wall_rays":sum(f["is_target_wall"] for f in result["ray_samples"]),
      "target_wall_room_rays":sum(f["is_target_wall"] and f["within_room_y"] and f["within_room_z"] for f in result["ray_samples"]),
      "adjacent_wall_rays":sum(f["is_target_wall"] and not f["within_room_y"] for f in result["ray_samples"]),
      "occluding_objects":sorted(set(f["object"] for f in result["ray_samples"] if f["object"] and not f["is_target_wall"]))}
    OUT.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print("SOUTH3_PROBE "+json.dumps(result["counts"]),flush=True)
    print("PROBE_RECEIPT "+str(OUT),flush=True)

if __name__=="__main__": main()
