"""Derive review dimensions from immutable native JSON receipts, not Blender or field survey."""
from pathlib import Path
from collections import defaultdict
import hashlib
import json

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
PROBE_PATH = ROOT.parent / "visualization" / "evidence" / "r01" / "North-room-face-probe.json"
TARGET_PATH = ROOT.parent / "visualization" / "evidence" / "r01" / "finish-scope-targets.json"
CHECK_PATH = PROJECT / "output" / "wieland_bathroom_continuation_20261122" / "native" / "checks" / "North-final-r01.json"
probe = json.loads(PROBE_PATH.read_text(encoding="utf-8-sig"))
targets = json.loads(TARGET_PATH.read_text(encoding="utf-8-sig"))
check = json.loads(CHECK_PATH.read_text(encoding="utf-8-sig"))
north_input = next(item for item in targets["inputs"] if item["unit"] == "North")
if north_input["sourceBlendSha256"] != check["fileSha256"]:
    raise ValueError("Source model identities differ")
if north_input["sha256"] != hashlib.sha256(PROBE_PATH.read_bytes()).hexdigest():
    raise ValueError("Probe receipt differs from target derivation")

def box(vertices):
    return [[min(v[k] for v in vertices), max(v[k] for v in vertices)] for k in range(3)]

def plane_groups(room):
    result = []
    for surface in room["surfaces"]:
        grouped = defaultdict(list)
        for polygon in surface["polygons"]:
            normal = polygon["worldNormal"]
            axis = max(range(3), key=lambda k: abs(normal[k]))
            verts = polygon["worldVertices"]
            if abs(normal[axis]) < 0.999 or max(v[axis] for v in verts)-min(v[axis] for v in verts) > 0.00001:
                continue
            plane = sum(v[axis] for v in verts)/len(verts)
            grouped[(axis, round(plane, 6), 1 if normal[axis] > 0 else -1, polygon["materialSlot"], polygon["material"])].append(polygon)
        for (axis, plane, sign, slot, material), polys in grouped.items():
            vertices = [vertex for poly in polys for vertex in poly["worldVertices"]]
            result.append({"object": surface["object"], "axis": "XYZ"[axis], "plane": plane, "normalSign": sign,
                           "material": material, "slot": slot, "polygonIds": [poly["index"] for poly in polys],
                           "bounds": box(vertices), "polygons": polys})
    return result

rooms = {room["name"]: room for room in probe["rooms"]}
powder_planes = plane_groups(rooms["Powder 2"])
bath_planes = plane_groups(rooms["Bath 4"])
fixed = {name: state for name, state in check["specialObjects"].items() if name.startswith("North Powder 2 |")}
mirror = fixed["North Powder 2 | 18-inch flush ceiling-height mirror"]["bounds"]
shelf = fixed["North Powder 2 | 1.5-inch Taj Mahal floating shelf"]["bounds"]
powder_target = next(target for target in targets["targets"] if target["id"] == "NLPW_existing_feature_plane")
feature_y = powder_target["planeCoordinateMetres"]
side_candidates = [plane for plane in powder_planes if plane["axis"] == "X"
                   and -8.9 < plane["plane"] < -7.4
                   and plane["bounds"][1][0] - 0.0001 <= feature_y <= plane["bounds"][1][1] + 0.0001
                   and plane["bounds"][2][1] > shelf[2][1]
                   and plane["bounds"][2][0] < mirror[2][1]]

fixture_groups = defaultdict(list)
for name, state in check["objects"].items():
    if name.startswith("North Bath 4 |") and not state.get("hideRender", False) and state.get("bounds"):
        pieces = name.split(" | ")
        fixture_groups[pieces[1] if len(pieces) > 1 else name].append({"name": name, "bounds": state["bounds"]})
fixtures = []
for sku, parts in fixture_groups.items():
    union = [[min(part["bounds"][axis][0] for part in parts), max(part["bounds"][axis][1] for part in parts)] for axis in range(3)]
    fixtures.append({"name": sku, "bounds": union, "parts": parts})

derived = {
    "powderMirrorWidthMm": (mirror[0][1] - mirror[0][0]) * 1000,
    "powderShelfTopZ": shelf[2][1],
    "powderMirrorTopZ": mirror[2][1],
    "powderMirrorHeightAboveShelfMm": (mirror[2][1] - shelf[2][1]) * 1000,
    "powderWallMinusMirrorFaceMm": (feature_y - mirror[1][1]) * 1000,
    "powderShelfWidthMm": (shelf[0][1] - shelf[0][0]) * 1000,
    "powderHostWidthMm": (powder_target["originalPolygonBoundsMetres"][0][1] - powder_target["originalPolygonBoundsMetres"][0][0]) * 1000,
}
left_wall = next(plane for plane in side_candidates if "11221731" in plane["object"] and plane["normalSign"] == 1)
right_wall = next(plane for plane in side_candidates if "12635534" in plane["object"] and plane["normalSign"] == -1)
x_min = left_wall["bounds"][0][0]
x_max = right_wall["bounds"][0][0]
z_min, z_max = shelf[2][1], mirror[2][1]

def clipped(poly, axis, bound, greater):
    if not poly:
        return []
    result = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        ina = a[axis] >= bound if greater else a[axis] <= bound
        inb = b[axis] >= bound if greater else b[axis] <= bound
        if ina:
            result.append(a)
        if ina != inb:
            ratio = (bound-a[axis])/(b[axis]-a[axis])
            result.append([a[k] + ratio*(b[k]-a[k]) for k in range(2)])
    return result

def rectangle_area_from_polygons(rect):
    area = 0
    for polygon in powder_target["originalPolygons"]:
        points = [[v[0], v[2]] for v in polygon["worldVertices"]]
        for axis, bound, greater in ((0, rect[0], True), (0, rect[1], False), (1, rect[2], True), (1, rect[3], False)):
            points = clipped(points, axis, bound, greater)
        if len(points) >= 3:
            area += abs(sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(points, points[1:]+points[:1]))) / 2
    return area

flanks = [
    {"name": "Viewer left / X-max / soap-dish flank", "rectXZMetres": [mirror[0][1], x_max, z_min, z_max]},
    {"name": "Viewer right / X-min", "rectXZMetres": [x_min, mirror[0][0], z_min, z_max]},
]
for flank in flanks:
    rect = flank["rectXZMetres"]
    flank["widthMm"] = (rect[1]-rect[0])*1000
    flank["heightMm"] = (rect[3]-rect[2])*1000
    flank["envelopeAreaM2"] = (rect[1]-rect[0])*(rect[3]-rect[2])
    flank["clippedSourcePolygonAreaM2"] = rectangle_area_from_polygons(rect)
    flank["areaDifferenceM2"] = flank["clippedSourcePolygonAreaM2"]-flank["envelopeAreaM2"]

raw_width_sum = sum(flank["widthMm"] for flank in flanks)
course_height = (derived["powderMirrorHeightAboveShelfMm"] - 2)/2
stock = {
    "scope": "Above-counter flank study only; raw native dimensions before actual perimeter allowances, kerfs, trimming and delivered caliber.",
    "twoEqualCoursesWithInitial2mmJoint": {
        "rawCutHeightMm": course_height,
        "jointCentreWorldZ": (z_min+z_max)/2,
        "topBottomMovementAllowances": "UNRESOLVED; subtract actual allowances before fabrication"
    },
    "Reed598x1198": {"rawStripsPerStock": 2, "stocksForTwoCourses": 2,
        "combinedStripWidthMm": raw_width_sum, "widthLeftForAllKerfsAndTrimsMm": 598-raw_width_sum,
        "heightLeftBeforeTrimsMm": 1198-course_height, "direction": "Reeds vertical; no rotation or mirroring"},
    "Topo1200x1200": {"rawStripsPerStock": 4, "stocksForTwoCourses": 1,
        "combinedStripWidthMm": 2*raw_width_sum, "widthLeftForAllKerfsAndTrimsMm": 1200-2*raw_width_sum,
        "heightLeftBeforeTrimsMm": 1200-course_height, "direction": "Unique non-overlapping strips; genuine full-face source still required"},
    "notPurchaseQuantity": True,
    "belowCounterAndConcealedScope": "Not included; existing finish/occlusion requires integrator confirmation"
}
front_y = next(target["planeCoordinateMetres"] for target in targets["targets"] if target["id"] == "N4_existing_fitting_wall_host")
return_plane = next(plane for plane in bath_planes if "18131310" in plane["object"] and plane["axis"] == "Y" and plane["normalSign"] == -1)
lower_back = next(plane for plane in bath_planes if "16072876" in plane["object"] and plane["axis"] == "X" and plane["normalSign"] == 1)
upper_back = next(plane for plane in bath_planes if "10534415" in plane["object"] and plane["axis"] == "X" and plane["normalSign"] == 1 and "Charcoal" in plane["material"])
mouth_x = return_plane["bounds"][0][1]
lower_x = lower_back["bounds"][0][0]
upper_x = upper_back["bounds"][0][0]
step_z = lower_back["bounds"][2][1]
head = next(item for item in fixtures if item["name"] == "04186703")
tile_centre = sum(head["bounds"][0])/2
tile_edges = [tile_centre - 0.299, tile_centre + 0.299]
joint_centres = [tile_edges[0]-0.001, tile_edges[1]+0.001]
contacts = []
for fixture in fixtures:
    for part in fixture["parts"]:
        b = part["bounds"]
        if b[0][1] < lower_x or b[0][0] > mouth_x:
            continue
        fronts = abs(b[1][0]-front_y) <= 0.002
        returns = abs(b[1][1]-return_plane["bounds"][1][0]) <= 0.002
        if fronts or returns:
            contacts.append({"name": part["name"], "side": "front" if fronts else "return", "bounds": b})
centred_joint = (lower_x+mouth_x)/2
hits_centre = [item["name"] for item in contacts if item["bounds"][0][0] <= centred_joint+0.001 and item["bounds"][0][1] >= centred_joint-0.001]
hits_full_tile = [item["name"] for item in contacts if any(item["bounds"][0][0] <= joint+0.001 and item["bounds"][0][1] >= joint-0.001 for joint in joint_centres)]
row_lines_a = [step_z-1.2, step_z-0.6, step_z, step_z+0.6]
row_lines_b = [step_z-1.2, step_z]
row_hits = {label: [item["name"] for item in contacts if any(item["bounds"][2][0] <= joint+0.001 and item["bounds"][2][1] >= joint-0.001 for joint in joints)]
            for label, joints in (("A", row_lines_a), ("B", row_lines_b))}
bath_study = {
    "status": "Conditional fitting-wall study within retained tile envelope; integrator to accept actual finish boundaries and returns",
    "frontWallY": front_y, "returnWallY": return_plane["bounds"][1][0],
    "mouthXFromExistingReturnEnd": mouth_x, "lowerBackX": lower_x, "upperBackX": upper_x,
    "nativeStepZ": step_z, "nativeStepDepthMm": (upper_x-lower_x)*1000,
    "lowerFittingWidthMm": (mouth_x-lower_x)*1000, "upperFittingWidthMm": (mouth_x-upper_x)*1000,
    "backRunBetweenWallPlanesMm": (return_plane["bounds"][1][0]-front_y)*1000,
    "wallCentredTwoColumnJointX": centred_joint, "contactEnvelopesCrossedByCentredJoint": hits_centre,
    "B598mmFullTileCentredOnRetainedHeadArm": {"tileCentreX": tile_centre, "fullTileBodyEdgesX": tile_edges,
        "fieldJointCentresX": joint_centres, "contactEnvelopeIntersections": hits_full_tile,
        "lowerEndCutsBeforePerimeterMm": [(tile_edges[0]-0.002-lower_x)*1000, (mouth_x-tile_edges[1]-0.002)*1000],
        "upperEndCutsBeforePerimeterMm": [(tile_edges[0]-0.002-upper_x)*1000, (mouth_x-tile_edges[1]-0.002)*1000]},
    "sharedStepDatumStudy": {"AHorizontalJointCentresZ": row_lines_a, "BHorizontalJointCentresZ": row_lines_b,
        "contactEnvelopeIntersections": row_hits, "qualification": "A field line at the step is a coordination datum only; actual ledge, movement treatment and tile/edge build-up remain open"},
    "tileContactEnvelopeCandidates": contacts,
}
result = {
    "status": "RECEIPT_DERIVED_COORDINATION_NOT_ACCEPTED_FINISH_LAYOUT",
    "sourceBlendSha256": check["fileSha256"],
    "inputs": [{"file": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} for path in (PROBE_PATH, TARGET_PATH, CHECK_PATH)],
    "powderFixedGeometry": fixed, "powderAdjacentPlaneCandidates": side_candidates, "derived": derived,
    "bath4OriginalPlanes": bath_planes, "bath4FixtureEnvelopes": fixtures,
    "powderAboveCounterFlanks": flanks, "powderCutStockStudy": stock, "bath4SetoutStudy": bath_study,
    "limits": ["Original source polygons, not a physical field survey or purchase quantity.",
               "Wall/mirror/stone envelopes are not silhouettes or an assembly detail.",
               "Pending accepted finish stops, genuine tile/profile and movement allowances.",
               "Source shelf span is not a wall width; original mask and occlusions still govern."]
}
(ROOT / "COMPACT_SETOUT_BASIS.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
print(json.dumps({"sourceBlendSha256": result["sourceBlendSha256"], "derived": derived,
                  "powderFlanks": flanks, "cutStockStudy": stock,
                  "bath4Study": {key: value for key, value in bath_study.items() if key != "tileContactEnvelopeCandidates"},
                  "contactEnvelopeCandidates": len(contacts)}, indent=2))
