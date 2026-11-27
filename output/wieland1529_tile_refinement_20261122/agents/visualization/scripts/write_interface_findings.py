"""Derive review notes from immutable read-only interface receipts."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "evidence/interfaces_r01"
raw = {unit: json.loads((FOLDER / f"{unit}-interface-probe.json").read_text(encoding="utf-8")) for unit in ("North", "South")}
summary = json.loads((FOLDER / "interface-summary.json").read_text(encoding="utf-8"))["units"]

def room(unit, name):
    return next(row for row in raw[unit]["rooms"] if row["name"] == name)

def part(unit, assembly_id, name_end):
    assembly = next(row for row in raw[unit]["fixtureAssemblies"] if row["assemblyId"] == assembly_id)
    return next(row for row in assembly["parts"] if row["object"].endswith(name_end))

def fixed(unit, room_name, end):
    return next(row for row in room(unit, room_name)["fixedObjects"] if row["object"].endswith(end))

def section_coordinate(unit, room_name, object_id, normal):
    candidates = []
    for target in summary[unit]["targets"]:
        if target["room"] != room_name:
            continue
        for section in target["sections"]:
            if section["object"].endswith(object_id) and section["normal"] == normal:
                assert abs(section["worldBounds"][0][1]-section["worldBounds"][0][0]) < 1e-7
                candidates.append(section["worldBounds"][0][0])
    assert candidates and max(candidates)-min(candidates) < 1e-7
    return candidates[0]

facts = {"dateUtc": datetime.now(timezone.utc).isoformat(), "status": "READ_ONLY_FINDINGS_NOT_APPEARANCE_APPROVAL", "powderFlanks": [], "roomClosures": []}
for unit, name, left_id, right_id in (("North", "Powder Room", "15803155", "10534455"), ("North", "Powder 2", "11221731", "12635534"), ("South", "Powder Room", "12613765", "12384940")):
    mirror = fixed(unit, name, "18-inch flush ceiling-height mirror")
    left = section_coordinate(unit, name, left_id, [1., 0., 0.])
    right = section_coordinate(unit, name, right_id, [-1., 0., 0.])
    facts["powderFlanks"].append({"unit": unit, "room": name, "leftInsideCornerX": left, "rightInsideCornerX": right,
        "mirrorX": mirror["worldBounds"][0], "mirrorZ": mirror["worldBounds"][2],
        "leftFlankMm": (mirror["worldBounds"][0][0]-left)*1000,
        "rightFlankMm": (right-mirror["worldBounds"][0][1])*1000,
        "leftCornerIfc": left_id, "rightCornerIfc": right_id})
for unit in ("North", "South"):
    for record in raw[unit]["rooms"]:
        overhead = [sample["overheadArchitecture"] for sample in record["verticalClosureSamples"] if sample["overheadArchitecture"]]
        floor = [sample["floorOrShowerHost"] for sample in record["verticalClosureSamples"] if sample["floorOrShowerHost"]]
        facts["roomClosures"].append({"unit": unit, "room": record["name"], "overheadHits": len(overhead),
            "overheadZ": [min(hit["point"][2] for hit in overhead), max(hit["point"][2] for hit in overhead)],
            "overheadObjects": sorted({hit["object"] for hit in overhead}),
            "floorHits": len(floor), "floorZ": [min(hit["point"][2] for hit in floor), max(hit["point"][2] for hit in floor)]})

n2_plate = part("North", "north-1-6", "Circular escutcheon")
low_wall = fixed("North", "Bath 2", "15501471")
cap = low_wall["worldBounds"][2][1]
contact = next(row for row in n2_plate["sourcePlaneContactCandidates"] if row["targetId"] == "N2_partial_height_wet_face")
facts["north2Ecostat"] = {"object": n2_plate["object"], "plateBounds": n2_plate["worldBounds"], "capZ": cap,
    "upperPlateAboveCapMm": (n2_plate["worldBounds"][2][1]-cap)*1000,
    "rearMostVertexAboveCapMm": (max(point[2] for point in contact["nearestWorldVertices"])-cap)*1000,
    "rearMostSignedOffsetMm": contact["signedRangeMetres"][0]*1000,
    "actualHost": "IFC | IfcWallStandardCase | 15501471", "legacyHost": "IFC | IfcWallStandardCase | 12459687"}
s4 = room("South", "Bath 4")
plate = part("South", "south-3-20", "Square inner plate")
frame = part("South", "south-3-20", "Flush drain frame")
drain_floor = next(row["hit"] for row in plate["nearestArchitectureFromBoundsCenter"] if row["direction"] == [0,0,-1])
facts["south4Drain"] = {"floorZAtDrain": drain_floor["point"][2], "floorObject": drain_floor["object"], "floorPolygon": drain_floor["evaluatedPolygonIndex"],
    "innerPlateBounds": plate["worldBounds"], "frameBounds": frame["worldBounds"],
    "plateTopAboveFloorMm": (plate["worldBounds"][2][1]-drain_floor["point"][2])*1000,
    "frameTopAboveFloorMm": (frame["worldBounds"][2][1]-drain_floor["point"][2])*1000}

lines = ["# Native finish interfaces — r01 read-only findings", "", "2026-11-22 · worker-11 · Preparatory evidence only. No material, geometry, camera or source-file change. No Gate2/Gate3/Deep Research or owner approval is implied.", "",
"## Receipt and integrity", "", "Sequential Blender 5.3.0 probes completed in 20.052 seconds (North) and 22.513 seconds (South). They inspected nine non-primary rooms, 39 nearby source-plane candidates, 65 non-primary fixture assemblies and 162 architecture objects. Existing full-model checks still cover all 85 assemblies / 407 fixture objects / 9,217 objects. Every object state and geometry/material fingerprint remained unchanged, and released plus staged source bytes matched their baseline SHA-256. No save, render or new camera occurred.", "",
"| Unit | Interface receipt SHA-256 | Bytes |", "| --- | --- | ---: |"]
for unit in ("North", "South"):
    row = summary[unit]
    lines.append(f"| {unit} | `{row['receiptSha256']}` | {row['receiptBytes']:,} |")
lines.extend(["", "Receipts: [North](evidence/interfaces_r01/North-interface-probe.json), [South](evidence/interfaces_r01/South-interface-probe.json). The exact executed probe and sequential launcher are in scripts/inspect_finish_interfaces.py and scripts/run_finish_interfaces.py; the receipt stores the probe hash. Offline reduction: scripts/summarize_finish_interfaces.py, scripts/query_interface_evidence.py and scripts/write_interface_findings.py. Do not rerun the launcher against existing output paths; it intentionally refuses overwrites.", "",
"## Powder inside corners correct the raw flank inference", "", "The following widths are between real intersecting inside-wall planes and the current mirror edges. They supersede widths measured from the entire source wall polygon. X-min/X-max identify model coordinate sides; screen-left/right depends on the viewing direction. They remain geometric extents, not a cut schedule or an allowance for joints, movement, edge finishing, trim and physical assembly. In the companion JSON, leftFlankMm/rightFlankMm mean X-min/X-max respectively.", "",
"| Room | Inside-corner X interval, m | Mirror X interval, m | X-min flank | X-max flank |", "| --- | --- | --- | ---: | ---: |"])
for row in facts["powderFlanks"]:
    lines.append(f"| {row['unit']} {row['room']} | {row['leftInsideCornerX']:.9f} to {row['rightInsideCornerX']:.9f} | {row['mirrorX'][0]:.9f} to {row['mirrorX'][1]:.9f} | {row['leftFlankMm']:.3f} mm / {row['leftFlankMm']/25.4:.3f} in | {row['rightFlankMm']:.3f} mm / {row['rightFlankMm']/25.4:.3f} in |")
lines.extend(["", "North main powder: the earlier 17.746-inch left value included the portion behind the left return, IFC15803155. Its actual inside corner is at X -9.956904411 m. Both corrected flanks are narrower than nominal 16-inch Espresso stock; this removes the raw-width objection, but it does not establish the supplied work size, face allocation, joint arrangement or approval. Right return: IFC10534455. North lower powder returns: IFC11221731 / IFC12635534. South powder returns: IFC12613765 / IFC12384940.", "",
"The lower-powder mirror top and observed ceiling underside are both Z 1.549399972 m. The feature host extends to Z 2.032000065 m; that extra height must not become visible tile area. North main mirror top is Z 4.851399899 m, coincident with the floor underside above; room-grid ceiling hits range slightly below it. At the 0.1 mm offset section, the GWB intersections shown are outside the actual flank, while the upper floor underside spans the room. South powder's real ceiling section crosses the feature face near Z 14.554 m, far below the raw wall top 14.833600044 m. Tiny modeled ceiling gaps/slopes and the actual exposed edge still need controlled visual review; a whole-wall height is not a visible-height verdict.", "",
"Original hidden counter/basin objects appear in the historical static lock register and are explicitly marked ineligible in these receipts. Do not use those hidden shapes as the current expressive shelf/counter. Current assembly objects and the full baseline remain the authority; counter/soap-dish cuts and physical backing details are still open.", "",
"## North Bath 2 current Ecostat condition", ""])
row = facts["north2Ecostat"]
lines.append(f"The current plate is on the low wall IFC15501471 at X -13.716104507 m, not the historical host IFC12459687. Its center's negative-X ray hits low-wall polygon 5. The cap is Z {cap:.9f} m; the plate top is Z {n2_plate['worldBounds'][2][1]:.9f} m, **{row['upperPlateAboveCapMm']:.3f} mm above the cap**. The rear-most vertex set reaches **{row['rearMostVertexAboveCapMm']:.3f} mm above the cap**. Its minimum signed offset to that wall plane is {row['rearMostSignedOffsetMm']:.3f} mm. The grip center is above the cap and its negative-X ray reaches the farther external wall IFC10534415. These are confirmed model-interface observations, not evidence of concealed backing or an instruction to move any fixture.")
lines.extend(["", "The opening/face coordinates already recorded in ROOM_FACE_ROUTING.md remain valid. Upper plate support, any return/cap finish and the unresolved tub identity require producer/prime decisions. Keep all parts fixed; do not fix this through a new shader, enlarged wall or unapproved fixture relocation. The independent new footprint confirms the author's approximately 74.8 mm concern.", "",
"## South Bath 4 actual fitting planes and drain", "",
"| Existing part | Current support-plane evidence | Rear-most modeled offset to current face |", "| --- | --- | ---: |",
"| 7.5-inch valve plate | West wall IFC16428619, X -2.844904661 m, +X normal; center ray hits polygon 30 | -0.488 mm |",
"| Levoir wall feet 1 and 2 | East/shared wall IFC16428814, X -1.320904613 m, -X normal; center rays hit polygon 1 | -0.296 mm |",
"| RP71648BNX round flange | Same east/shared wall, polygon 1 | -0.296 mm |",
"| 6924110-BNX bar feet | Same east/shared wall, polygons 0/1 | +0.303 mm |",
"| 6947110-BNX bar feet and 6950110-BNX tissue foot | Same east/shared wall | Approximately 0 mm |", "",
"The valve, rail and arm legacy labels all cite IFC16428805, but their evaluated geometry shows two opposing side walls. The front wall is Y 22.656608582 m. Proposed joint avoidance and flat support zones must use the current footprints in the receipt, not those labels. Rear-most vertex sets are not mounting-hole dimensions or verified bearing surfaces. Negative fractions of a millimetre are existing model intersections; none provides room for a new 9 mm overlay. The current stone/wood back is X -1.320877075 m, approximately 0.028 mm into the existing face.", ""])
row = facts["south4Drain"]
lines.append(f"The drain center casts down to source floor polygon {row['floorPolygon']} at Z {row['floorZAtDrain']:.9f} m. The modeled frame top is {row['frameTopAboveFloorMm']:.3f} mm above that plane and the inner plate top is {row['plateTopAboveFloorMm']:.3f} mm above it. Room-grid floor hits range only by about 0.01 mm; the nearby upward source polygons are flat or have normals within roughly 0.000012 of vertical. **No sloped pan, tile cuts/falls, waterproofing or drain-flange assembly is established by this model evidence.** It cannot release either proposed Anti-Slip pan. The parent material's Capri name is a shared shader container; actual room branches are recorded in NATIVE_SURFACE_LAYERS.md and must be evaluated separately.")
lines.extend(["", "## Sampled floor and overhead closure", "", "Each room uses 25 XY sample points at the planning grid, with separate up/down architecture-only rays. This table reports hit elevations, not field measurements or approved tile heights. Furniture, freestanding fixtures and mirror visibility are not part of these rays. A corner or edge may differ from the sample grid.", "",
"| Room | Overhead Z range, m | Floor/shower-host Z range, m | Hits, overhead/floor |", "| --- | --- | --- | ---: |"])
for row in facts["roomClosures"]:
    lines.append(f"| {row['unit']} {row['room']} | {row['overheadZ'][0]:.6f} to {row['overheadZ'][1]:.6f} | {row['floorZ'][0]:.6f} to {row['floorZ'][1]:.6f} | {row['overheadHits']}/{row['floorHits']} |")
lines.extend(["", "North Bath 3 includes ten hits on the modeled shower host at Z 5.3086 m and fifteen on the surrounding floor at 5.2832 m. That 25.4 mm level difference is not proof of an accepted pan product or slope. North Bath 4 sees the floor underside above, not a separately sampled ceiling. South Bath 4's east wall top is below the sampled ceiling; retained infill/upper conditions must be checked in a controlled view instead of extending its whole-host material blindly.", "",
"## Limits and next bounded review", "",
"Automatically collected source_tile_plane entries are nearby geometry candidates from a search envelope. Some include an adjacent room's shower liner, a window return or a large shared wall. For example, North Bath 2 candidates 8/9 belong to the nearby North Bath 3 shower. Their attached room label records the search context, not an accepted material scope. Never convert this set directly into a material allowlist. Exact intersection points can also extend beyond the envelope because a large polygon intersects it; clip and inspect before treating any segment as a finish limit.", "",
"The finite read-only probe is complete. Remaining evidence consists of actual visible finish extents/edge details, current expressive counter and soap-dish bearing, genuine face packs/work sizes, unchanged physical fixture support, and construction information not present in the native model. Further uncontrolled probing cannot supply missing manufacturer or assembly facts. Review current revisions in REVISION_RECONCILIATION_R02.md; original critic totals and material dispositions stay attached to their reviewed revisions.", "",
"Appearance remains HELD. A bounded derivative study requires prime's exact scope after critic and material QA disposition and Deep Research handling. Any later candidate must be independently reopened, rechecked against all geometry/fixture/material/packed-resource locks, and rendered with manifest-controlled before/after cameras plus full-room views. No final signoff or release has been requested from the owner.", ""])
facts_path = FOLDER / "interface-findings.json"
report_path = ROOT / "INTERFACE_FINDINGS_R01.md"
assert not facts_path.exists() and not report_path.exists()
facts_path.write_text(json.dumps(facts, indent=2, ensure_ascii=False), encoding="utf-8")
report_path.write_text("\n".join(lines), encoding="utf-8")
print(json.dumps({"status": "INTERFACE_FINDINGS_WRITTEN", "reportBytes": report_path.stat().st_size, "powderFlanks": facts["powderFlanks"], "north2": facts["north2Ecostat"], "south4Drain": facts["south4Drain"]}, ensure_ascii=True))
