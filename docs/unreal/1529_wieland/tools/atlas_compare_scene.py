"""Read-only compare live actor states against the pre-pilot UE 5.9 snapshot."""
import asyncio
import datetime
import json
from pathlib import Path

import unreal

BASE = Path(__file__).resolve().parent.parent / "review/phase20/atlas_integration"
SNAPSHOT = BASE / "ue_snapshot_20261115.json"
RESULT = BASE / "pilot_postfix/post_pilot_actor_compare.json"

async def compare():
    old = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    before = {a["path"]: a for a in old["actors"]}
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()
    seen = set()
    changes = []
    for i, a in enumerate(actors):
        key = a.get_path_name()
        seen.add(key)
        original = before.get(key)
        if original is None:
            changes.append({"path":key,"type":"added"})
            continue
        loc = a.get_actor_location()
        rot = a.get_actor_rotation()
        scale = a.get_actor_scale3d()
        components = []
        for c in a.get_components_by_class(unreal.StaticMeshComponent):
            mesh = c.get_editor_property("static_mesh")
            mats = [c.get_material(j) for j in range(c.get_num_materials())]
            components.append({
                "component":c.get_name(),
                "mesh":mesh.get_path_name() if mesh else None,
                "materials":[m.get_path_name() if m else None for m in mats],
                "visible":bool(c.get_editor_property("visible")),
                "cast_shadow":bool(c.get_editor_property("cast_shadow"))
            })
        now = {
            "label":a.get_actor_label(False),
            "loc":[loc.x,loc.y,loc.z],
            "rot":[rot.pitch,rot.yaw,rot.roll],
            "scale":[scale.x,scale.y,scale.z],
            "editor_hidden":a.is_hidden_ed(),
            "components":components
        }
        differences = []
        for field,value in now.items():
            if original[field] != value:
                differences.append(field)
        if differences:
            changes.append({"path":key,"fields":differences})
        if i%100 == 0:
            await asyncio.sleep(0)
    for key in before.keys() - seen:
        changes.append({"path":key,"type":"removed"})
    dirty_maps = [p.get_path_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()]
    dirty_content = [p.get_path_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()]
    out = {
        "timestamp_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "baseline":str(SNAPSHOT),
        "baseline_actor_count":len(before),"live_actor_count":len(actors),
        "change_count":len(changes),"changes":changes[:100],
        "temp_truth_cameras":sum(a.get_actor_label(False)=="TEMP_truth_camera" for a in actors),
        "dirty_maps":dirty_maps,"dirty_content":dirty_content
    }
    RESULT.parent.mkdir(parents=True,exist_ok=True)
    RESULT.write_text(json.dumps(out,indent=2),encoding="utf-8")
    return {k:v for k,v in out.items() if k!="changes"}
