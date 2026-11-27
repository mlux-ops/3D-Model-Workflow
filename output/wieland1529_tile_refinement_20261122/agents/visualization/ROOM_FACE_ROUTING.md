# Existing room faces — native routing for proposed tile extents

2026-11-22 · worker-11 · **READ-ONLY PREPARATION. No candidate extent or material change accepted.**

The sequential North and South probes both exited 0, with original and staged source hashes, every object state, geometry/UV/curve fingerprint and material graph fingerprint unchanged. No scene was saved or rendered. They examined 60 North and 54 South eligible wall/shower host objects around the nine non-primary rooms. Existing separate furniture/fixture objects were retained and not altered.

## Proposed dry-wall anchors now located

The following planes are confirmed source geometry. Full polygon bounds can extend beyond the room or above its finished ceiling. A room-facing normal and existing material-slot match locate a surface; they do not establish the accepted finish area or permit changing the entire host.

| Room / target | Exact source object suffix and room-facing plane | Slot / source polygon IDs | Integration consequence |
| --- | --- | --- | --- |
| North Bath 2 controls and vanity backing | IFC IfcWallStandardCase **12459687**; X **-12.293704987 m**, normal **-X** | Slot 0, polygons **0, 1**; White Dove paint | The same source plane appears in wet and vanity camera sightlines. Separate proposed wet/dry materials require explicit boundaries on this plane; a global paint replacement is unsafe. |
| North Bath 3 vanity backing | IFC IfcWallStandardCase **16437951**; X **-13.766904831 m**, normal **+X** | Slot 0, polygons **0, 1**; White Dove paint | The plane extends behind the shower region. The source shower front bound is Y **23.405904770 m**. That is a model coordination datum, not automatic approval of the tile stop. Preserve the glass and its boundary. |
| South Bath 2 vanity backing | IFC IfcWallStandardCase **12590818**; X **-7.442304611 m**, normal **+X** | Slot 0, polygons **4, 5**; warm-white fallback | Whole plane spans Y **12.299758911–14.461934090 m**. Wet/dry extent and return/corner stops must be confirmed; identify the associated wet end face separately. |
| South Bath 3 vanity backing | IFC IfcWall **10870528**; X **-1.225654602 m**, normal **-X** | Slot 2: **133, 135, 136, 139, 141–145, 147, 148, 199, 200**; slot 3: **140** | The same plane/material-host selection extends over **10 m** in Y beyond this room. Two source material slots contribute near the vanity. Preserve other rooms, window/recess geometry and the existing conditional shader behavior. |
| South Bath 4 wet/vanity backing | IFC IfcWallStandardCase **16428814**; X **-1.320904613 m**, normal **-X** | Slot 0, polygons **0, 1**; Ribbed-named compound material | Whole source plane spans Y **22.656608582–24.796558380 m**. Existing Ribbed mask stops at Y **23.6102009 m**; the vanity center sightline reaches Y **24.1390438 m**, outside that mask. A raw slot name does not prove the dry wall is currently ribbed. |
| North Lower Powder feature plane | IFC IfcWallStandardCase **18798112**; Y **21.188171387 m**, normal **+Y** | Slot 0, polygons **0, 1, 18, 19, 22, 23, 34, 36, 40, 42, 43, 49**; Indigo Edge | Full source X bounds are **-8.683730125 to -7.543904781 m**. Mirror/opening and room occlusion control the visible flanks; do not infer cut widths from the entire host rectangle. |

Exact original vertices, source slots, complete bounds and source file hashes are in [finish-scope-targets.json](evidence/r01/finish-scope-targets.json). Its `acceptedFinishExtent` fields are deliberately false. [NATIVE_SURFACE_LAYERS.md](NATIVE_SURFACE_LAYERS.md) remains the authority for recorded current tile branch masks and precedence.

## North Bath 2 niche and partial-height wall

IFC wall **12459747** contains the real recess. Its Copper front plane is Y **22.421659470 m**, normal -Y. The Sandstone back is Y **22.510559082 m**, normal -Y, polygons **33, 34**, slot 2.

| Existing part | Source plane / polygons | Existing material | Measured model relationship |
| --- | --- | --- | --- |
| Back | Y 22.510559082 m; polygons 33, 34 | Sandstone niche, slot 2 | About **88.899612 mm** behind the front wall plane. |
| Sill | Z 6.502399921 m; polygons 35–39 | White Dove paint, slot 1 | About **1,219.200134 mm** above source floor reference Z 5.283199787 m. |
| Head | Z 6.959599972 m; polygons 40–43 | White Dove paint, slot 1 | Clear modeled height **457.200051 mm** above sill. |

The rear face extends to X -12.242904663 m, beyond the controls-wall front plane at X -12.293704987 m. Its complete rear width therefore cannot be presented as the visible opening width without considering the adjoining wall. Preserve all current cut topology and overlapping/return conditions.

The proposed full niche wrap must handle the currently painted sill and head as well as the existing back material. Remaining end/return treatment requires the actual visible junction and accepted edge detail; it is not solved by replacing the Sandstone image.

The partial-height wall is IFC IfcWallStandardCase **15501471**. Its inside wet face is X **-13.716104507 m**, normal +X, polygons **4, 5**. Source Y limits are **21.577108383–22.421659470 m**; Z limits are **5.283199787–6.502399921 m**, a modeled height of about **1,219.2 mm / 48 in**. Its top is polygons **10, 11**, normal +Z. Do not extend it into a full-height solid wall or replace existing glazing to fit a tile brief.

These are source-model dimensions, not field measurements, waterproofing acceptance, verified sill falls or fabrication instructions. The scheduled/native tub identity and size discrepancy remains open.

## North Bath 4 principal-wall caution

The fitting-wall host IFC IfcWall **16275500** has a room-facing +Y plane at Y **23.415433884 m**, polygons **0–7**. Those original polygons span X **-13.944705009 to -10.229954720 m**, beyond the bathroom and beyond the current wet tile selection. The recorded Charcoal shader mask limits X approximately **-13.8992004 to -12.9027996 m**, with a separate Z extent.

Consequently neither the whole host plane nor the current rectangular mask alone proves the complete architectural fitting-wall boundary requested by the critic. A revised Clay/Bone finish extent must state the actual corner/opening stops. This is a scope coordination item; no new wall or room geometry is required or authorized by this note.

## Sightline limitations and corrected qualification

The probe cast a 5 x 5 grid through the recorded camera geometry against selected **wall/shower host meshes**. It deliberately omitted separate mirrors, fixtures and other non-wall objects for backing-wall attribution. This is not an optical image or a visible-area takeoff. A ray can pass through an omitted mirror or opening and hit a reverse wall face; that center hit must not replace the verified room-side powder finish plane.

**Correction to the immutable r01 probe's wording:** glazing inside the selected North Bath 3 shower host was still present. Ten shower-view rays correctly report slot 2, `North Bath 3 | Clear shower glass with softened reflection`. Those are glazing hits, not tile candidates. The original raw object/slot/material data are correct. The exact r01 script is archived as [inspect_room_faces_r01.py](scripts/inspect_room_faces_r01.py), with its SHA-256 independently matched to both receipts; the current script now states this limitation precisely. No probe was replayed to fix wording, and no scene changed.

Original faces before modifiers were queried; all identified primary backing-wall hits above have no modifiers. Source polygon extents and their 150 mm planning-search-envelope clips are recorded separately. Search clips must never become a finish boundary by accident.

## Native evidence

- [North-room-face-probe.json](evidence/r01/North-room-face-probe.json) and [South-room-face-probe.json](evidence/r01/South-room-face-probe.json): fresh native polygon, slot, static object and sightline records; unchanged-scene checks.
- [finish-scope-targets.json](evidence/r01/finish-scope-targets.json): 12 explicit plane targets with original polygons, exact source hashes, archived-probe hash and niche calculations.
- [derive_finish_scope_targets.py](scripts/derive_finish_scope_targets.py): reproducible offline selection and dimensional derivation.
- [summarize_room_face_probe.py](scripts/summarize_room_face_probe.py): bounded read-only summaries by unit, room, object and plane.
- [POWDER_FINISH_PLANES.md](POWDER_FINISH_PLANES.md): independently derived North/South main-powder room-side finish planes and mirror comparison.

All native appearance remains held under the [Gate 2 disposition](GATE2_DISPOSITION.md). No product, material assignment, source mesh, r01 file, fixture, camera or light has changed.
