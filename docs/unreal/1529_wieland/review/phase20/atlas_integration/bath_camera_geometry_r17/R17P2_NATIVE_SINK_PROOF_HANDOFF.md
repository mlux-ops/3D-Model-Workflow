# R17P2 — prime UE5.9 two-camera sink triangle and screenshot proof

**Worker result:** ready-to-run native script, Python AST passed, **no Unreal execution by worker**. This is limited to two actual R14 owner-eye positions and source lavatory meshes. It performs no room containment or additional camera-body sweeps; only request those **after** actual stills show a usable vanity.

Script: `R17P2_PRIME_NATIVE_BATH_SINK_TRIANGLE_AND_TWO_STILLS.py`

Prime run in **idle UE5.9 editor**, with active `/Game/Wieland1529/L_Site_M4` and its Level viewport displaying the same postprocess/exposure conditions as the R16 source screenshots:

```python
import runpy
g = runpy.run_path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase20\atlas_integration\bath_camera_geometry_r17\R17P2_PRIME_NATIVE_BATH_SINK_TRIANGLE_AND_TWO_STILLS.py')
result = await g['run']()
```

The entrypoint is **async** so the editor can draw the screenshots while waiting. It rejects existing output paths, wrong scene, moved original owner points, different R14 SHA or R16 native receipt SHA, and failed original static body/floor gates. It reads the existing level viewport camera/FOV, sets the viewport (no CameraActor is spawned), captures two stills via native `AutomationLibrary.take_high_res_screenshot`, restores the original viewport camera/FOV in `finally`, then writes one new JSON receipt. It does not touch the scene, actors, level saves, material assets, routes, cvars or exposure controls.

| Actual original owner point | Eye XYZ (cm) | Source mesh | Aim hypothesis (AABB top) | Target orientation, degrees |
| --- | --- | --- | --- | --- |
| North R14 168 | `[-1271,-2438,688]` | `L_W1529_NorthTriplex.StaticMeshActor_110` | `[-1353.51,-2450.76,612.19]` | yaw −171.21; pitch −42.24 |
| South R14 18 | `[-263,-2335,1013]` | `L_W1529_SouthPenthouse.StaticMeshActor_1758` | `[-155.27,-2450.45,920.44]` | yaw −46.98; pitch −30.38 |

The geometric evidence is **exact LOD0 source mesh triangle raycast** (transformed into world space; triangle ID, vertices, barycentric coordinates, normal and impact), independently compared with the first rendered-world `Visibility` collision hit. Since a target at the top of a world AABB need not coincide with a rendered sink triangle, a missing source triangle or an earlier wall/glass/door first hit means **HOLD**, even if a screenshot is captured. No claim about a specific sink counter or physical basin face is made until the native result proves it.

Expected outputs, newly created once inside this folder:

- `R17P2_NORTH_R14_POINT168_FOV84_1920x1080.png`
- `R17P2_SOUTH_R14_POINT18_FOV84_1920x1080.png`
- `R17P2_NATIVE_TWO_STILLS_SINK_TRIANGLES_RECEIPT.json`

**Source-exposure gate:** the existing project can apply manual EV100 to a **piloted CameraActor**, but that changes the world transiently and is outside this probe's strict read-only scope. This script uses the original viewport exposure **unchanged** and records `source_exposure_match_certified: false` for both stills. Before accepting their visual comparison, prime must independently establish the viewport's current exposure equivalence to R16 source shots. The existing R18 South offscreen SceneCapture2D shot from the same R14 point18 was severely overexposed; it does **not** meet the matched-exposure requirement. This R17P2 uses the existing level viewport, avoiding that offscreen capture path, but still cannot claim verified fixed EV.

If a screenshot shows usable vanity and first native source mesh hit supports it, the **next distinct read-only test** is a bounded source-room shell enclosure and camera-body corridor sweep. In North, the original owner point166/door crossing is known blocked even when the static body at point168 is clear. South room containment is still unverified. The owner-facing film remains **HOLD** until these are resolved and the images are visually accepted. No mirror or additional bathroom fixture is claimed by this script.

The worker did not create, alter or review any source R14/R15 outputs. No Unreal native execution is claimed.
