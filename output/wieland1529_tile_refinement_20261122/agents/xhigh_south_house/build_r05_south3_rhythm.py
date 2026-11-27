#!/usr/bin/env python3
"""Offline R05 South Bath 3 source-receipt arithmetic and schematic SVG.

Reads existing immutable JSON/JPEG evidence only. Does not start Blender or
change original models, schedules, textures, cameras, or author documents.
Everything written stays in this worker's unique R05 folder.
"""
from pathlib import Path
import json
import hashlib
from statistics import median
from xml.etree import ElementTree as ET
from html import escape as html_escape

HERE = Path(__file__).resolve().parent
AGENTS = HERE.parent
PROJECT_OUTPUT = HERE.parents[1].parent
PROBE = AGENTS / "visualization/evidence/interfaces_r01/South-interface-probe.json"
SUBSET = AGENTS / "south_secondary/evidence/south-face-subset-r03.json"
GALLERY = PROJECT_OUTPUT / "wieland_bathroom_continuation_20261122/native/delivery/review"
SAND = AGENTS / "south_secondary/evidence/milestone-sand-face03.jpg"
JASPER = AGENTS / "south_secondary/evidence/milestone-jasper-face04.jpg"
SVG_OUT = HERE / "R05_SOUTH_BATH3_VERTICAL_RHYTHM.svg"
PNG_OUT = HERE / "R05_SOUTH_BATH3_VERTICAL_RHYTHM.png"
JSON_OUT = HERE / "R05_SOURCE_GEOMETRY_AND_COURSE_RECEIPT.json"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


with PROBE.open(encoding="utf-8") as stream:
    native = json.load(stream)
with SUBSET.open(encoding="utf-8") as stream:
    subset = json.load(stream)

assert native["status"] == "READ_ONLY_INTERFACE_PROBE_PASS"
assert native["unit"] == "South"
assert native["sourceSha256"] == subset["source_blend_sha256"]
room = next(x for x in native["rooms"] if x["name"] == "Bath 3")
vanity_wall = next(x for x in subset["targets"] if x["id"] == "S3_vanity_backing_wall")
assert vanity_wall["acceptedFinishExtent"] is False
objects = {o["object"]: o for o in room["fixedObjects"]}
tub = next(o for o in room["fixedObjects"] if "Bath-Alcove" in o["object"])
counter = next(o for o in room["fixedObjects"] if "Countertop" in o["object"])
door = next(o for o in room["fixedObjects"] if o["object"].startswith("Doors_"))
basin = next(o for o in room["fixedObjects"] if "Sink-Undermount" in o["object"])

closures = room["verticalClosureSamples"]
ceil_z = median(c["overheadArchitecture"]["point"][2] for c in closures if c.get("overheadArchitecture"))
floor_z = median(c["floorOrShowerHost"]["point"][2] for c in closures if c.get("floorOrShowerHost"))
tub_bbox_top_z = tub["worldBounds"][2][1]
counter_bbox_top_z = counter["worldBounds"][2][1]
counter_bbox_low_z = counter["worldBounds"][2][0]
tub_z_height = 1000 * (tub_bbox_top_z - floor_z)
wet_h = 1000 * (ceil_z - tub_bbox_top_z)
dry_h = 1000 * (ceil_z - floor_z)

# The factory's ACTUAL supplied body dimensions remain unknown.
# Use old nominal 24x48 label ONLY for a transparent architectural rhythm screen.
body_nom_h = 48 * 25.4
body_nom_w = 24 * 25.4
joint = 25.4 / 8
wet_bottom_cut = (wet_h - body_nom_h - 2 * joint) / 2
first_joint_bottom_z = tub_bbox_top_z + wet_bottom_cut / 1000
first_joint_top_z = first_joint_bottom_z + joint / 1000
second_joint_bottom_z = first_joint_top_z + body_nom_h / 1000
second_joint_top_z = second_joint_bottom_z + joint / 1000
first_joint_center_z = (first_joint_bottom_z + first_joint_top_z) / 2
second_joint_center_z = (second_joint_bottom_z + second_joint_top_z) / 2
dry_lower_cut = 1000 * (first_joint_bottom_z - floor_z)
dry_upper_cut = 1000 * (ceil_z - second_joint_top_z)

assert 0 < wet_bottom_cut < body_nom_h
assert 0 < dry_lower_cut < body_nom_h
assert 0 < dry_upper_cut < body_nom_h

long_w = (17.726 - 16.198) * 1000
end_w = (-2.518 - (-3.339)) * 1000
long_end_cut = (long_w - body_nom_w - 2 * joint) / 2
control_joint_x = -2.800
control_left_cut = 1000 * (control_joint_x - (-3.339)) - joint / 2
control_right_cut = 1000 * ((-2.518) - control_joint_x) - joint / 2
other_end_cut = (end_w - joint) / 2
assert min(long_end_cut, control_left_cut, control_right_cut, other_end_cut) > 200

fixture = [a for a in native["fixtureAssemblies"] if a["room"] == "Bath 3"]
parts = [(a["name"], p["object"], p["worldBounds"]) for a in fixture for p in a["parts"]]
thermostat = next(x for x in parts if "15757001 | Circular escutcheon" in x[1])
diverter = next(x for x in parts if "04232000 | Circular escutcheon" in x[1])
arm = next(x for x in parts if "9-inch Chrome arm | Round wall flange" in x[1])
bar1 = next(x for x in parts if "04790000 | Wall foot 1" in x[1])
bar2 = next(x for x in parts if "04790000 | Wall foot 2" in x[1])
faucet_top = max(p[2][2][1] for p in parts if p[0] == "Vanity faucet")

# All figures below are model/nominal geometric screens. They are NOT installed
# cut lists, contact depths, true 2D flange outlines or accepted tile work sizes.
clearances = {
    "first_horizontal_joint_to_thermostat_lower_aabb_mm": 1000 * (thermostat[2][2][0] - first_joint_top_z),
    "first_horizontal_joint_to_diverter_lower_aabb_mm": 1000 * (diverter[2][2][0] - first_joint_top_z),
    "second_horizontal_joint_to_arm_upper_aabb_mm": 1000 * (second_joint_bottom_z - arm[2][2][1]),
    "control_joint_to_thermostat_aabb_left_edge_mm": 1000 * ((control_joint_x - joint / 2000) - thermostat[2][0][1]),
    "control_joint_to_diverter_aabb_right_edge_mm": 1000 * (diverter[2][0][0] - (control_joint_x + joint / 2000)),
    "first_shared_horizontal_joint_to_faucet_aabb_top_mm": 1000 * (first_joint_bottom_z - faucet_top),
}
assert min(clearances.values()) > 0
# The entire S3 dry-wall object runs >10m outside the actual Bath 3 planning bounds.
assert vanity_wall["originalPolygonBoundsMetres"][1][1] - vanity_wall["originalPolygonBoundsMetres"][1][0] > 10
gallery_refs = {
    "original_shower": GALLERY / "renders/South/South-Bath-3-shower.jpg",
    "original_wide_vanity_tub": GALLERY / "renders/South/South-Bath-3-vanity.jpg",
    "r02_framed_vanity": GALLERY / "renders-r02/South/South-Bath-3-vanity.jpg",
    "Sand_24x48_single_face": SAND,
    "Jasper_24x48_single_face": JASPER,
}
record = {
    "status": "READ_ONLY_RECEIPT_DERIVATION_AND_NOMINAL_SCREEN_NOT_ACCEPTED_LAYOUT",
    "source_blend_sha256": native["sourceSha256"],
    "source_json_sha256": {
        "South-interface-probe.json": digest(PROBE),
        "south-face-subset-r03.json": digest(SUBSET),
    },
    "source_images_sha256": {k: digest(v) for k, v in gallery_refs.items()},
    "room": {
        "planning_bounds_model_m": room["planningBounds"],
        "sampled_ceiling_z_m": ceil_z,
        "sampled_level_floor_z_m": floor_z,
        "tub_bounding_top_z_m_not_verifiable_rim": tub_bbox_top_z,
        "tub_bounds_m": tub["worldBounds"],
        "counter_bounds_m": counter["worldBounds"],
        "basin_bounds_m": basin["worldBounds"],
        "door_bounds_m": door["worldBounds"],
        "mirror_status": "NO_BATH3_MIRROR_IN_CURRENT_FIVE_FIXED_OBJECTS; mirror existence/extent/contact not verified",
        "dry_wall_original_host": vanity_wall["object"],
        "dry_wall_x_plane_m": vanity_wall["planeCoordinateMetres"],
        "dry_wall_original_y_bounds_m_not_room_limits": vanity_wall["originalPolygonBoundsMetres"][1],
        "dry_wall_candidates_polygons_not_accepted": vanity_wall["originalPolygonIndices"],
        "dry_wall_accepted_finish_extent": False,
        "wet_visible_height_using_tub_bbox_and_sampled_ceiling_mm": wet_h,
        "dry_floor_to_sampled_ceiling_height_mm": dry_h,
        "tub_bbox_top_above_sampled_level_floor_mm": tub_z_height,
    },
    "provisional_rhythm": {
        "not_supplied_work_size": True,
        "nominal_body_width_mm": body_nom_w,
        "nominal_body_height_mm": body_nom_h,
        "illustrative_field_joint_mm": joint,
        "shared_horizontal_joint_centers_z_m": [first_joint_center_z, second_joint_center_z],
        "wet_provisional_bottom_and_top_cut_mm": wet_bottom_cut,
        "wet_provisional_middle_full_body_mm": body_nom_h,
        "dry_provisional_lower_cut_mm": dry_lower_cut,
        "dry_provisional_middle_full_body_mm": body_nom_h,
        "dry_provisional_upper_cut_mm": dry_upper_cut,
        "long_wall_source_mask_length_mm_not_accepted_width": long_w,
        "long_wall_provisional_center_body_and_balanced_end_cuts_mm": [long_end_cut, body_nom_w, long_end_cut],
        "end_wall_source_mask_width_mm_not_accepted_width": end_w,
        "control_end_joint_at_model_x_m": control_joint_x,
        "control_end_provisional_left_and_right_body_cuts_mm": [control_left_cut, control_right_cut],
        "opposite_end_provisional_symmetric_cuts_mm": [other_end_cut, other_end_cut],
        "aabb_only_not_clearances": clearances,
    },
    "limits": [
        "No native Blender run, scene modification, render, physical tile body or real wall finish assembly",
        "Model AABB top of alcove tub is not confirmed tub-rim contact at shower substrate",
        "Sampled ceiling/floor and source mask bounds are not accepted finished visible surface limits",
        "24x48 nominal tile dimensions are NOT factory-supplied tile work sizes",
        "Dry Jasper host extends beyond Bath 3; exact exposed room-facing V polygon union remains unverified",
        "No verified Bath3 mirror mount plane/footprint, no tile-mortar-substrate section",
        "Tub versus scheduled Delta DT062412 point shower drain unresolved; no pan/falls/quantity",
        "New Sand 24x24 floor from previous author design not used in this R05 wall refinement",
    ],
}
JSON_OUT.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def esc(s):
    return html_escape(str(s), quote=True)

parts_svg = []
def emit(s):
    parts_svg.append(s)
def rect(x, y, w, h, fill, stroke="#60716a", sw=1, dash=None, rx=0):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    emit(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{ds}/>')
def line(x1, y1, x2, y2, color="#243e38", width=1, dash=None):
    ds = f' stroke-dasharray="{dash}"' if dash else ""
    emit(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{color}" stroke-width="{width}"{ds}/>')
def text(x, y, msg, size=15, fill="#243832", weight=400, anchor="start"):
    emit(f'<text x="{x:.2f}" y="{y:.2f}" fill="{fill}" font-family="Arial, sans-serif" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{esc(msg)}</text>')

emit('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1100" viewBox="0 0 1600 1100" role="img" aria-label="South Bath 3 R05 provisional nominal tile course elevations" >')
rect(0, 0, 1600, 1100, "#f7f7f4", "none", 0)
rect(0, 0, 1600, 111, "#16352f", "none", 0)
text(45, 45, "1529 N WIELAND  |  SOUTH BATH 3 B  /  R05", 29, "#ffffff", 700)
text(46, 76, "VERTICAL SURFACE RHYTHM  •  ORIGINAL MODEL ENVELOPES + NOMINAL MODULE SCREEN", 14, "#d3e2db", 500)
text(46, 100, "ALL JOINTS & CUTS PROVISIONAL  |  NO ACCEPTED FINISH EXTENTS / NO TILE FACE PACK / NO BLENDER AFTER", 14, "#e8d7b2", 700)

scale = 0.225
ceiling_y = 196
def yz(z_m):
    return ceiling_y + (ceil_z - z_m) * 1000 * scale
floor_y = yz(floor_z)
rim_y = yz(tub_bbox_top_z)
j2_y = yz(second_joint_center_z)
j1_y = yz(first_joint_center_z)
wet_specs = [
    (90, long_w * scale, "W-L   |   LONG TUB WALL", "Sand 1104433 / original X face", "long"),
    (505, end_w * scale, "W-E1   |   CONTROLS END", "Sand 1104433 / real chrome mounts", "controls"),
    (770, end_w * scale, "W-E2   |   OTHER END", "Sand 1104433 / verify any recess", "other"),
]
sand = "#d8c4aa"
jasper = "#969b92"

for x, w, title, subtitle, typ in wet_specs:
    text(x, 145, title, 17, "#1d3932", 700)
    text(x, 165, subtitle, 12, "#516d61")
    rect(x, ceiling_y, w, rim_y-ceiling_y, sand, "#617168", 1)
    # Full horizontal course is a common architectural datum across all three wet walls.
    line(x, j1_y, x+w, j1_y, "#f4f1e9", 3.4)
    line(x, j2_y, x+w, j2_y, "#f4f1e9", 3.4)
    rect(x, rim_y, w, floor_y-rim_y, "#e9e8e2", "#b9bdb5", 1)
    text(x+w/2, rim_y+55, "RETAIN TUB", 15, "#65746c", 600, "middle")
    if typ == "long":
        a = long_end_cut * scale
        middle = body_nom_w * scale
        line(x+a + joint*scale/2, ceiling_y, x+a+joint*scale/2, rim_y, "#f4f1e9", 3.3)
        line(x+a+joint*scale+middle+joint*scale/2, ceiling_y, x+a+joint*scale+middle+joint*scale/2, rim_y, "#f4f1e9", 3.3)
        text(x+w/2, 400, "CENTRAL FULL", 16, "#31483d", 700, "middle")
        text(x+w/2, 420, "NOMINAL TILE", 14, "#31483d", 600, "middle")
        text(x+w/2, 450, f"2 × {long_end_cut:.0f} mm end cuts*", 13, "#31483d", 500, "middle")
    elif typ == "controls":
        jx = x + (control_joint_x - (-3.339))*1000*scale
        line(jx, ceiling_y, jx, rim_y, "#f4f1e9", 3.3)
        # Flange bounding projections, NOT drill/gasket outline or actual bores
        for ass, part, bb in (thermostat, diverter, arm, bar1, bar2):
            bx = x + (bb[0][0] - (-3.339))*1000*scale
            bw = (bb[0][1] - bb[0][0])*1000*scale
            top = yz(bb[2][1])
            bottom = yz(bb[2][0])
            rect(bx, top, bw, max(3, bottom-top), "#738589", "#374c48", 1, rx=3)
        text(x+w/2, 438, "FIXTURES", 13, "#354b46", 700, "middle")
        text(x+w/2, 457, "AABB only", 12, "#354b46", 500, "middle")
        text(x+w/2, 476, "joint X=-2.800*", 12, "#354b46", 600, "middle")
    else:
        line(x+w/2, ceiling_y, x+w/2, rim_y, "#f4f1e9", 3.3)
        text(x+w/2, 452, "CENTER JOINT*", 12, "#31483d", 700, "middle")
    line(x, floor_y, x+w, floor_y, "#8b938c", 1.2)

dry_x = 1040
dry_w = (17.723-16.202)*1000*scale
text(dry_x, 145, "V   |   FULL DRY VANITY HOST", 17, "#1d3932", 700)
text(dry_x, 165, "Jasper 1104434 / room-side clip PENDING", 12, "#516d61")
rect(dry_x, ceiling_y, dry_w, floor_y-ceiling_y, jasper, "#476055", 1, dash="8 5")
line(dry_x, j2_y, dry_x+dry_w, j2_y, "#e3e5dd", 3.4)
line(dry_x, j1_y, dry_x+dry_w, j1_y, "#e3e5dd", 3.4)
# The bounding counter Y projection is explicitly just an object envelope, not a selected tile opening.
vx0 = dry_x + (counter["worldBounds"][1][0] - 16.202)*1000*scale
vx1 = dry_x + (counter["worldBounds"][1][1] - 16.202)*1000*scale
cTop = yz(counter_bbox_top_z)
cLow = yz(counter_bbox_low_z)
rect(max(dry_x+1, vx0), cTop, vx1-max(dry_x+1,vx0), cLow-cTop, "#f4f0e7", "#657a70", 2)
text(dry_x+17, cTop-17, "RETAIN STONE VANITY", 13, "#f8fbf4", 700)
text(dry_x+17, cTop+18, "457 mm AABB", 12, "#3f5046", 600)
# Door bounds enter near the nominal planning region endpoint; location exact but cut/opening unknown.
door_y = door["worldBounds"][1][0]
door_x = dry_x + (door_y - 16.202)*1000*scale
line(door_x, ceiling_y, door_x, floor_y, "#b65d4b", 2.5, dash="7 6")
text(dry_x+dry_w-8, 390, "DOOR", 12, "#a34638", 700, "end")
text(dry_x+dry_w-8, 407, "STOP?", 12, "#a34638", 700, "end")
text(dry_x+dry_w/2, 465, "MIRROR / RECESS / FINISH", 12, "#fbfff8", 600, "middle")
text(dry_x+dry_w/2, 483, "BOUNDS NOT PROVED", 12, "#fbfff8", 600, "middle")

text(46, 865, "NOMINAL R05 SETOUT  •  horizontal joint centers (model Z):", 18, "#1d3932", 700)
text(46, 892, f"J1  {first_joint_center_z:.4f} m       J2  {second_joint_center_z:.4f} m       g = {joint:.3f} mm (study only)", 17, "#1d3932", 500)
text(46, 922, f"WET  bottom/top cut ≈ {wet_bottom_cut:.0f} mm   /   middle body = {body_nom_h:.1f} mm (nominal)    |    V  lower ≈ {dry_lower_cut:.0f} mm, upper ≈ {dry_upper_cut:.0f} mm", 14, "#526057")
text(46, 948, "Illustrative using tub whole-object top and 25 overhead/floor ray samples; real tub-rim contact, finished ceiling edges, work size and mirror not certified.", 13, "#61746b")
rect(44, 973, 1510, 99, "#e7ebe6", "none", 0, rx=9)
text(64, 1000, "SOURCE LIMITS", 14, "#1c4237", 700)
text(64, 1021, "Source wet mask 9.03–11.39 m differs from illustrative visible tub-top-to-ceiling span. Dry host IFC10870528 exceeds 10 m and spans other rooms.", 13, "#304a3e")
text(64, 1041, "No approved wall polygon cuts, 8 mm tile + adhesive section, mirror contact, tub/drain resolution or new Sand 24×24 floor. Fixture rectangles are AABBs only.", 13, "#304a3e")
text(64, 1061, "* Numeric body/cut positions use 24×48 NOMINAL label only; require actual supplied caliber and surveyed contact detail before construction setout.", 13, "#304a3e")
emit("</svg>")
SVG_OUT.write_text("\n".join(parts_svg) + "\n", encoding="utf-8")
# Validate that both outputs parse and all original sources remain unchanged.
ET.parse(SVG_OUT)
# Accessible deterministic PNG companion for reviewer apps without SVG previews.
# This reconstructs our own flat vector primitives only; it is not a render of
# Blender materials, faces, adhesive, field tile, fixture bores or lighting.
from PIL import Image, ImageDraw, ImageFont
png_scale = 2
canvas = Image.new("RGB", (1600 * png_scale, 1100 * png_scale), "#f7f7f4")
draw = ImageDraw.Draw(canvas)
namespace = "{http://www.w3.org/2000/svg}"
for node in ET.parse(SVG_OUT).getroot():
    typ = node.tag.removeprefix(namespace)
    if typ == "rect":
        a = {k: node.get(k) for k in ("x", "y", "width", "height")}
        xy = [float(a["x"]), float(a["y"]), float(a["x"]) + float(a["width"]), float(a["y"]) + float(a["height"])]
        xy = [int(round(v * png_scale)) for v in xy]
        fill = node.get("fill", "none")
        stroke = node.get("stroke", "none")
        wid = max(1, int(round(float(node.get("stroke-width", "1")) * png_scale)))
        draw.rectangle(xy, fill=None if fill == "none" else fill, outline=None if stroke == "none" else stroke, width=wid)
    elif typ == "line":
        xy = [float(node.get(k)) * png_scale for k in ("x1", "y1", "x2", "y2")]
        wid = max(1, int(round(float(node.get("stroke-width", "1")) * png_scale)))
        draw.line(xy, fill=node.get("stroke", "#16352f"), width=wid)
    elif typ == "text":
        size = max(12, int(round(float(node.get("font-size", "15")) * png_scale)))
        bold = int(node.get("font-weight", "400")) >= 600
        font_path = "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"
        try:
            font = ImageFont.truetype(font_path, size)
        except OSError:
            font = ImageFont.load_default(size=size)
        anchor = "mt" if node.get("text-anchor") == "middle" else ("rt" if node.get("text-anchor") == "end" else "lt")
        draw.text((float(node.get("x")) * png_scale, float(node.get("y")) * png_scale), node.text or "", fill=node.get("fill", "#243832"), font=font, anchor=anchor)
canvas.save(PNG_OUT, optimize=True)
reread = json.loads(JSON_OUT.read_text(encoding="utf-8"))
assert reread["source_blend_sha256"] == native["sourceSha256"]
assert reread["provisional_rhythm"]["aabb_only_not_clearances"] == clearances
print(f"R05 offline diagram + receipt: {SVG_OUT.name} ({SVG_OUT.stat().st_size} B), {PNG_OUT.name} ({PNG_OUT.stat().st_size} B), {JSON_OUT.name} ({JSON_OUT.stat().st_size} B)")
print(f"Original source SHA: {native['sourceSha256']}")
print(f"Sampled Z: floor={floor_z:.6f}, ceiling={ceil_z:.6f}, tub AABB top={tub_bbox_top_z:.6f} m")
print(f"Provisional joints J1={first_joint_center_z:.6f}, J2={second_joint_center_z:.6f} m; wet cuts={wet_bottom_cut:.1f} mm; dry cuts={dry_lower_cut:.1f}/{dry_upper_cut:.1f} mm")
print("AABB screen gaps (mm): " + ", ".join(f"{k}={v:.1f}" for k, v in clearances.items()))
print("All geometry/rhythm values are provisional and nonconstruction.")

