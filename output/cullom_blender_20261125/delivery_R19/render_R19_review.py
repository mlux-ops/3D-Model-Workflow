import bpy, json
from pathlib import Path
from mathutils import Vector

root=Path(bpy.data.filepath).resolve().parent
out=root/"inspection"; out.mkdir(exist_ok=True)
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=1400
scene.render.resolution_y=1050
scene.render.resolution_percentage=80
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
scene.view_settings.view_transform='AgX'
scene.render.image_settings.color_mode='RGBA'
scene.render.filepath=str(out/"R19_review.png")

targets=[
    ("01 | Phase1 exterior corner","01_Exterior_Corner.png"),
    ("02 | Roof enclosure and parapet","02_Roof_Cover.png"),
    ("10 | First floor axonometric","03_First_Floor.png"),
    ("11 | Second floor axonometric","04_Second_Floor.png"),
    ("12 | Lower level axonometric","05_Lower_Level.png"),
]
records=[]
for name,filename in targets:
    cam=bpy.data.objects.get(name)
    if cam is None or cam.type!='CAMERA':
        records.append({"camera":name,"status":"MISSING"}); continue
    scene.camera=cam
    scene.render.filepath=str(out/filename)
    bpy.ops.render.render(write_still=True)
    records.append({"camera":name,"status":"RENDERED","file":filename,"resolution":[scene.render.resolution_x*scene.render.resolution_percentage//100,scene.render.resolution_y*scene.render.resolution_percentage//100]})

def bounds(o):
    ps=[o.matrix_world @ Vector(v) for v in o.bound_box]
    return [[min(p[i] for p in ps) for i in range(3)],[max(p[i] for p in ps) for i in range(3)]]
parts={}
for mark in ("W104","W108","W113"):
    parts[mark]={}
    for suffix in ("head wall","sill wall","head","sill","IGU","jamb L","jamb R","multi-slide meeting stile"):
        o=bpy.data.objects.get(mark+" | "+suffix)
        if o:
            b=bounds(o); axis=1 if mark=="W104" else 0
            parts[mark][suffix]={"width_in":(b[1][axis]-b[0][axis])*39.37007874015748,"bounds_m":b}
doors=[{"name":o.name,"bounds_m":bounds(o)} for o in bpy.data.objects if o.name.startswith("R19 |") and o.get("door_mark")]
report={"renders":records,"window_components":parts,"door_meshes":len(doors),"door_geometry":doors}
(out/"R19_RENDER_AND_GEOMETRY_REVIEW.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
print(json.dumps({"renders":records,"window_components":parts,"door_meshes":len(doors)},indent=2))
