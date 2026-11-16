"""Targeted native 1533 roof capture after the existing XY material correction.

One unique output filename; never overwrites previous roof review evidence.
Editor state and temporary camera/exposure changes are restored in finally.
"""
import asyncio
import json
from pathlib import Path
import unreal
import wieland_truth as wt
import wieland_lighting as wl
import wieland_interiors as wi

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "review/phase20/atlas_integration/pilot_postfix"
STATE = {}
TASK = None
CAMERA = (-1000, -900, 2100)
TARGET = (-2650, -1250, 1400)
NAME = "1533_roof_post_xy_atlas_pilot"
OTHER = {
    "1448_street_pre_copy": ((11650, -600, 900), (11690, 1804, 750), 65)
}

async def run(name, camera, target, field_of_view):
    old_pre = wt.cvar("r.EyeAdaptation.CachedLightingPreExposure")
    old_append = wt.cvar(wt.APPEND)
    old_nanite = wt.cvar(wt.NANITE_MODE)
    old_camera = None
    screen_messages_hidden = False
    try:
        if old_nanite != 0:
            raise RuntimeError("Native Nanite mode must be zero before pilot")
        OUT.mkdir(parents=True, exist_ok=True)
        png = OUT / (name + "_realtime.0000.png")
        if png.exists():
            raise RuntimeError("Pilot image already exists; refusing to overwrite: " + str(png))
        wt.begin("S2")
        cam = wl.by_label(wt.CAMERA_LABEL)
        old_camera = {
            "location":cam.get_actor_location(),
            "rotation":cam.get_actor_rotation(),
            "fov":cam.camera_component.get_editor_property("field_of_view")
        }
        cam.set_actor_location(unreal.Vector(*camera), False, False)
        cam.set_actor_rotation(wi.look_at(camera, target), False)
        cam.camera_component.set_editor_property("field_of_view", field_of_view)
        wt.cvar("r.EyeAdaptation.CachedLightingPreExposure", 7)
        unreal.SystemLibrary.execute_console_command(wl.world(), "DisableAllScreenMessages")
        screen_messages_hidden = True
        await asyncio.sleep(2)
        record = await wt.render(name, "rt", str(OUT), 1920, 1080,
                                 samples=8, warm_up_frames=64, nanite_mode=0)
        STATE.update(active=False, result=record, image=str(png))
    except Exception as exc:
        STATE.update(active=False, error=repr(exc))
    finally:
        if old_camera:
            cam = wl.by_label(wt.CAMERA_LABEL)
            cam.set_actor_location(old_camera["location"], False, False)
            cam.set_actor_rotation(old_camera["rotation"], False)
            cam.camera_component.set_editor_property("field_of_view", old_camera["fov"])
        wt.end()
        wt.cvar("r.EyeAdaptation.CachedLightingPreExposure", old_pre)
        wt.cvar(wt.APPEND, old_append)
        if screen_messages_hidden:
            unreal.SystemLibrary.execute_console_command(wl.world(), "EnableAllScreenMessages")
        STATE["restored"] = {
            "nanite_mode":wt.cvar(wt.NANITE_MODE),
            "append":wt.cvar(wt.APPEND),
            "pre_exposure":wt.cvar("r.EyeAdaptation.CachedLightingPreExposure")
        }
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / (name + "_receipt.json")).write_text(
            json.dumps(STATE, indent=2, default=str), encoding="utf-8")

def start(name=NAME):
    global TASK
    if STATE.get("active"):
        raise RuntimeError("Atlas pilot capture already active")
    STATE.clear()
    camera, target, fov = OTHER.get(name, (CAMERA, TARGET, 65))
    if name != NAME and name not in OTHER:
        raise ValueError("Unknown approved pilot target: "+name)
    STATE.update(active=True, target=name)
    TASK = asyncio.create_task(run(name,camera,target,fov))
    return dict(STATE)

def status():
    return dict(STATE)
