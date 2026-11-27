# DIAG01 read-only native preflight — first-pass fail / changed-method recovery gate

**Date:** 2026-11-22. **No source/model save, no render, no camera/material changes.** Original background process terminated before visibility ray testing.

## Observed first-pass failure

- Executed exactly one Blender 5.3.0 background opening of the original North r01, with `--factory-startup --disable-autoexec`.
- Source file SHA256 before/after was **76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d**, unchanged.
- Original preexisting UI Blender **PID 20288** remained the only Blender process after the tool process exited.
- The single-use JSON `DIAG01_NATIVE_PREFLIGHT.json` records `NO_GO_INSPECTION_EXCEPTION` at original script line 75: `assert len(bpy.data.objects)==5059`. Runtime 0.05 sec after file open. It did not record actual count, so **we do not know the Blender data-object count from the failed run**.
- Control-flow evidence: all checks preceding line75 were executed without raising, including one identified shower mesh, all six expected polygon-slot/normal pairs, three Emerald material source names, each wet slot contributing only two polygons, and three material user scans. Their values were not serialized before the later exception, so **do not represent them as independently checked JSON readback**.

## Recovered baseline semantics

- `agents/visualization/scripts/inspect_native.py` line 126 enumerates **`for obj in scene.objects`** to record material users. The frozen `North-native-baseline.json` summary reports **5059 objects** from that scene inspection, 46 assemblies, 49 cameras, 141 lights, source SHA 76c803....
- The original `native/inspect_scene.py` line145 **explicitly distinguishes** `objectCount=len(scene.objects)` from `dataObjectCount=len(bpy.data.objects)`. Those are separate measurements. `bpy.data.objects` can include unlinked/orphan/other-scene objects; a mismatch with scene-based 5059 is **not itself a source-integrity error**.
- Independent archived `North-native-baseline.json.objectStates` is the exact scene-name/state inventory, **not an independent numeric receipt for all data-block objects**. No verified historical `dataObjectCount` value was located in the retained audit JSON. Hence it is incorrect to invent one.

## Exact changed-method retry (separate written prime authorization)

- **At most one additional Blender background OPEN ONLY**, without source or derivative save, rendering, edits or camera creation. Read the unchanged r01 and the frozen 5059-name native snapshot.
- Test **`len(scene.objects)==5059`** and **exact sorted scene object-name set equality** against frozen `North-native-baseline.json.objectStates`. Record **both actual counts**: `len(scene.objects)` and `len(bpy.data.objects)`; enumerate only the data-only names and assert `data_count = scene_count + len(data_only)` with every scene member present in bpy.data. This is an exact **data-object conservation/partition assertion**, not falsely comparing the data count to an unavailable historical numeric reference.
- If any data-only object participates in the active scene, if any frozen scene name differs, if the data-object count cannot be explained as a superset, or if relevant material users differ, **NO-GO**; no automatic bypass.
- Use a **distinct versioned output receipt** `DIAG01_NATIVE_PREFLIGHT_R02.json` and new log `DIAG01_BLENDER_STDOUT_R02.log`; preserve failed files byte-identical. Also write the exact source SHA before and after externally.
- Inspect exact 6 polygon slots/normals, 46 fixture assemblies, 49 original source cameras, original camera/settings receipt and camera visibility rays only after the integrity gates. The six r02 framing overrides are manifest reconstruction settings and not six newly saved native cameras.
- This procedure supports a **potential preflight-only GO** if scene/state, masks, resources and geometric visibility are sufficiently proven. **It never authorizes an image/derivative/model material modification or product/assembly PASS.**
