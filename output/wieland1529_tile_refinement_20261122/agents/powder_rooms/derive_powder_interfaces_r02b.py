"""Derive powder-only inside corners and sampled closures from immutable receipts.
This reads JSON, writes only this role folder, and never opens Blender.
"""
from pathlib import Path
from datetime import datetime, timezone
from html import escape
import hashlib
import json
import pymupdf

ROLE = Path(__file__).resolve().parent
SOURCE = ROLE.parent / "visualization/evidence/interfaces_r01"
EXPECTED = {
    "North": "7430a8608ebf2d5e27ef420680da2b1e20973363f8cada0095483801802d2304",
    "South": "ac1dd8fe54cdf45b8db21462c786129b3793be587fba944307563a992326f3d5",
}
RETURNS = {"North": ("15803155", "10534455"), "South": ("12613765", "12384940")}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

previous_path = ROLE / "POWDER_FACE_EVIDENCE_R02A.json"
previous_hash = digest(previous_path)
previous = load(previous_path)
result = {
    "revision": "r02b",
    "dateUtc": datetime.now(timezone.utc).isoformat(),
    "status": "READ_ONLY_INTERFACE_DERIVATION_NOT_APPEARANCE_OR_CONSTRUCTION_ACCEPTANCE",
    "earlierTopologySha256": previous_hash,
    "units": {},
    "limits": [
        "Inside corners are intersecting native wall planes; not field dimensions or cut allowances.",
        "Overhead ranges are 25 architecture-only room-grid samples, not a complete exposed edge.",
        "Course ranges omit perimeter clearances and actual adhesive/edge/mount information.",
        "No source scene was opened, edited, saved or rendered."
    ],
}
for unit in ("North", "South"):
    path = SOURCE / f"{unit}-interface-probe.json"
    before = digest(path)
    assert before == EXPECTED[unit], (unit, "unexpected receipt hash")
    raw = load(path)
    assert raw["status"] == "READ_ONLY_INTERFACE_PROBE_PASS"
    assert all(raw[k] for k in ("allObjectStatesUnchanged", "geometryAndMaterialFingerprintsUnchanged", "sourceAndStagedBytesUnchanged"))
    assert raw["sourceSha256"] == previous["units"][unit]["sourceBlendSha256"]
    room = next(r for r in raw["rooms"] if r["name"] == "Powder Room")
    mirrors = [o for o in room["fixedObjects"] if o["object"].endswith("18-inch flush ceiling-height mirror") and o["eligibleInActiveViewLayer"]]
    assert len(mirrors) == 1
    mirror = mirrors[0]
    corners = []
    corner_sources = []
    for object_id, normal in zip(RETURNS[unit], ([1., 0., 0.], [-1., 0., 0.])):
        sections = [s for t in raw["targets"] if t["room"] == "Powder Room" for s in t["architecturalSections"] if s["object"].endswith(object_id) and [round(n, 6) for n in s["worldNormal"]] == normal]
        points = [p for s in sections for p in s["intersectionWorldPoints"]]
        assert points, (unit, object_id, "missing corner section")
        xs = [p[0] for p in points]
        assert max(xs) - min(xs) < 1e-7
        corners.append(xs[0])
        corner_sources.append({"ifc": object_id, "object": sections[0]["object"], "normal": normal, "sectionPolygonIds": sorted({s["evaluatedPolygonIndex"] for s in sections})})
    ceiling_hits = [s["overheadArchitecture"] for s in room["verticalClosureSamples"] if s["overheadArchitecture"]]
    floor_hits = [s["floorOrShowerHost"] for s in room["verticalClosureSamples"] if s["floorOrShowerHost"]]
    assert len(ceiling_hits) == len(floor_hits) == 25
    ceiling = [min(h["point"][2] for h in ceiling_hits), max(h["point"][2] for h in ceiling_hits)]
    floor = [min(h["point"][2] for h in floor_hits), max(h["point"][2] for h in floor_hits)]
    mirror_x = mirror["worldBounds"][0]
    mirror_z = mirror["worldBounds"][2]
    coordinate_flanks = [(mirror_x[0] - corners[0])*1000, (corners[1] - mirror_x[1])*1000]
    front_flanks = coordinate_flanks if unit == "North" else coordinate_flanks[::-1]
    upper_heights = [(z - mirror_z[0])*1000 for z in ceiling]
    course_ranges = {}
    if unit == "North":
        course_ranges["N-PW-A"] = {"basis": "Two nominal 812.8 mm bodies plus two 3.175 mm joints above mirror bottom", "terminalRemainderMm": [h - 2*812.8 - 2*3.175 for h in upper_heights], "actualWorkSizeKnown": False}
        course_ranges["N-PW-B"] = {"basis": "1198 mm center body plus two 3 mm joints; balanced end cuts", "eachBalancedEndMm": [(h - 1198 - 6)/2 for h in upper_heights]}
    else:
        for scheme, length in (("S-PW-A", 1200), ("S-PW-B", 1198)):
            course_ranges[scheme] = {"basis": f"{length} mm center body plus two 3 mm joints; balanced end cuts", "eachBalancedEndMm": [(h - length - 6)/2 for h in upper_heights]}
    result["units"][unit] = {
        "sourcePath": str(path), "receiptSha256": before,
        "sourceBlendSha256": raw["sourceSha256"], "sourceReceiptUnchanged": digest(path) == before,
        "insideCornerX": corners, "cornerSources": corner_sources,
        "mirrorObject": mirror["object"], "mirrorBounds": mirror["worldBounds"],
        "insideSpanMm": (corners[1] - corners[0])*1000,
        "coordinateFlanksMm": {"xMin": coordinate_flanks[0], "xMax": coordinate_flanks[1]},
        "frontViewFlanksMm": {"left": front_flanks[0], "right": front_flanks[1]},
        "frontViewDirection": "+X to right" if unit == "North" else "-X to right",
        "sampledFloorZ": floor, "sampledOverheadZ": ceiling,
        "sampledOverheadMinusMirrorTopMm": [(z - mirror_z[1])*1000 for z in ceiling],
        "sampleCountEachDirection": 25, "upperFieldEnvelopeMmRange": upper_heights,
        "courseCoordinationRangesNoPerimeterClearance": course_ranges,
        "northNominal16inFlankWidthObjectionClosed": unit == "North" and max(front_flanks) < 406.4,
    }
    assert result["units"][unit]["sourceReceiptUnchanged"]
assert digest(previous_path) == previous_hash
(ROLE / "POWDER_INTERFACE_EVIDENCE_R02B.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1100" height="890" viewBox="0 0 1100 890">', '<rect width="1100" height="890" fill="#faf8f3"/>']
def text(x, y, value, size=12, color="#292824", bold=False):
    weight = ' font-weight="bold"' if bold else ''
    svg.append(f'<text x="{x}" y="{y}" font-family="Helvetica" font-size="{size}" fill="{color}"{weight}>{escape(value)}</text>')
text(30, 32, "POWDER WALLS | INSIDE CORNERS AND OVERHEAD EVIDENCE", 20, bold=True)
text(30, 55, "r02b / independently derived from immutable native receipts. Product choices remain unchanged.", 13)
text(30, 77, "Grey: full source surface. Teal: inside-corner envelope to sampled overhead. Objects: retained bounds only.")
text(30, 97, "No candidate rendering, field measurement, final cut schedule or physical assembly approval is shown.")
for index, unit in enumerate(("North", "South")):
    row = result["units"][unit]
    old = previous["units"][unit]
    bounds = old["planeCheck"]["wallBoundsMetres"]
    floor = row["sampledFloorZ"][0]
    left = 95 + index*535
    bottom = 655
    scale = 3.85/.0254
    def point(x, z):
        return left + ((x - bounds[0][0]) if unit == "North" else (bounds[0][1] - x))*scale, bottom - (z-floor)*scale
    text(left-50, 130, unit.upper() + " MAIN POWDER", 16, bold=True)
    for p in old["polygons"]:
        points = ' '.join(f'{point(v[0],v[2])[0]:.3f},{point(v[0],v[2])[1]:.3f}' for v in p["worldVertices"])
        svg.append(f'<polygon points="{points}" fill="#dfd9ce" stroke="#c7c1b5" stroke-width="0.7"/>')
    x0, x1 = row["insideCornerX"]
    a = point(x0, floor)
    b = point(x1, row["sampledOverheadZ"][1])
    svg.append(f'<rect x="{min(a[0],b[0]):.3f}" y="{min(a[1],b[1]):.3f}" width="{abs(a[0]-b[0]):.3f}" height="{abs(a[1]-b[1]):.3f}" fill="none" stroke="#286f73" stroke-width="2.5"/>')
    for keyword, fill in (("mirror", "#e6ebe8"), ("vessel", "#45413b"), ("shelf", "#eee4d1")):
        obj = next(v for k,v in old["retainedGeometry"].items() if keyword in k)
        ob = obj["bounds"]
        a, b = point(ob[0][0], ob[2][0]), point(ob[0][1], ob[2][1])
        svg.append(f'<rect x="{min(a[0],b[0]):.3f}" y="{min(a[1],b[1]):.3f}" width="{abs(a[0]-b[0]):.3f}" height="{abs(a[1]-b[1]):.3f}" fill="{fill}" stroke="#66645d" stroke-width="1"/>')
    text(left-50, 682, f'Inside-corner span: {row["insideSpanMm"]/25.4:.3f} in', 13, bold=True)
    f = row["frontViewFlanksMm"]
    text(left-50, 704, f'Front left / right flanks: {f["left"]/25.4:.3f} / {f["right"]/25.4:.3f} in', 12)
    d = row["sampledOverheadMinusMirrorTopMm"]
    text(left-50, 726, f'25 overhead hits vs mirror top: {d[0]:+.3f} to {d[1]:+.3f} mm', 12)
    text(left-50, 748, "Room-grid samples do not resolve the entire exposed top edge.", 11)
    if unit == "North":
        text(left-50, 770, "17.746 in raw flank included hidden wall behind the left return.", 11, "#286f73")
    else:
        text(left-50, 770, "Front left is the X-max side; preserve the slight asymmetry.", 11, "#286f73")
svg.append('<line x1="30" y1="793" x2="1070" y2="793" stroke="#c4bcae"/>')
text(30, 817, "North width objection closed: both real inside-corner flanks fit within nominal 16 in stock; actual caliber remains unknown.", 13)
text(30, 841, "Still open: current expressive-object contacts, true exposed edges, full faces/profile, physical mirror assembly and native appearance.", 12)
text(30, 865, "Evidence/hash/course ranges: POWDER_INTERFACE_EVIDENCE_R02B.json. All final review, research and prime-signoff gates remain open.", 11)
svg.append('</svg>')
target = ROLE / "POWDER_INTERFACE_EVIDENCE_R02B.svg"
target.write_text('\n'.join(svg)+'\n', encoding="utf-8")
with pymupdf.open(target) as doc:
    doc[0].get_pixmap(matrix=pymupdf.Matrix(1,1), alpha=False).save(ROLE / "POWDER_INTERFACE_EVIDENCE_R02B_review.png")
print(json.dumps({"status": result["status"], "sourceReceiptsUnchanged": True, "units": {u: {k: v[k] for k in ("insideSpanMm", "frontViewFlanksMm", "sampledOverheadMinusMirrorTopMm", "courseCoordinationRangesNoPerimeterClearance")} for u,v in result["units"].items()}}, indent=2))
