"""Screen old mask-course heights against evaluated current fitting envelopes."""
from pathlib import Path
from datetime import datetime, timezone
from hashlib import sha256
import json

OWN = Path(__file__).resolve().parent
DEST = OWN / "evidence" / "coordination_r07"
source = json.loads((DEST / "Bath4-current-interface-summary.json").read_text(encoding="utf-8"))
mask_path = OWN / "evidence" / "mask_layout_study.json"
mask = json.loads(mask_path.read_text(encoding="utf-8"))
floor_z = source["verticalClosure"]["floorRangeMetres"][0]
front_y = 22.65660858154297
base_z = mask["source_wall_mask"]["Z"]["min_m"]
joint = mask["joint_mm"]
parts = [p for p in source["selectedParts"] if any(c["axis"] == "X" for c in p["sourcePlaneContacts"])]
inputs = []
for part in parts:
    contact = next(c for c in part["sourcePlaneContacts"] if c["axis"] == "X")
    inputs.append({"part": part["object"], "sku": part["sku"], "host": contact["object"], "body_Y_from_front_mm": [(v-front_y)*1000 for v in part["worldBounds"][1]], "body_Z_from_sampled_floor_mm": [(v-floor_z)*1000 for v in part["worldBounds"][2]], "rear_vertex_Z_from_sampled_floor_mm": [(v-floor_z)*1000 for v in contact["nearestVertexBounds"][2]], "minimum_signed_offset_mm": contact["signedRangeMetres"][0]*1000})

screens = []
for scheme, shift in [("A-W",0),("B-W",0),("A-W",40),("B-W",60)]:
    study = next(s for s in mask["studies"] if s["id"] == scheme)
    rows = list(study["rows"])
    rows[0] += shift
    rows[-1] -= shift
    cursor = (base_z-floor_z)*1000
    joints = []
    for body in rows[:-1]:
        cursor += body
        joints.append([cursor,cursor+joint])
        cursor += joint
    overlaps = []
    separation = []
    for part in inputs:
        body_low,body_high = part["body_Z_from_sampled_floor_mm"]
        rear_low,rear_high = part["rear_vertex_Z_from_sampled_floor_mm"]
        for index,(low,high) in enumerate(joints,1):
            overlap = max(0.0,min(body_high,high)-max(body_low,low))
            separation.append(max(body_low-high,low-body_high,0.0))
            if overlap > 0:
                overlaps.append({"part":part["part"],"sku":part["sku"],"host":part["host"],"joint_number":index,"joint_Z_from_floor_mm":[low,high],"projected_body_overlap_mm":overlap,"intersects_rear_vertex_Z_envelope":max(0.0,min(rear_high,high)-max(rear_low,low))>0})
    screens.append({"legacy_study":scheme,"illustrative_vertical_shift_mm":shift,"body_row_lengths_mm":rows,"joint_Z_from_floor_mm":joints,"projected_body_intersections":overlaps,"minimum_vertical_body_envelope_separation_mm":min(separation),"qualification":"Conditional one-dimensional screening only if the old main-wall horizontal course levels are continued onto all proposed side/dry faces; no vertical joints, holes, edges, visible upper limits, movement joints or physical assembly are accepted. Shifted cases are examples, not selected setting-out."})

report={"created_utc":datetime.now(timezone.utc).isoformat(),"source_interface_sha256":source["source_receipts"][0]["sha256"],"source_mask_sha256":sha256(mask_path.read_bytes()).hexdigest(),"front_Y_m":front_y,"sampled_floor_Z_m":floor_z,"legacy_mask_base_Z_m":base_z,"inputs":inputs,"screens":screens,"qualification":"Native envelope arithmetic only, not construction clashes, field tolerances, revised accepted scheme or installation approval. Every source and fitting remains unchanged."}
out=DEST / "Bath4-course-interface-screen.json"
out.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
print(json.dumps({"source_parts":len(inputs),"screens":[{"study":s["legacy_study"],"shift_mm":s["illustrative_vertical_shift_mm"],"overlaps":[{"sku":p["sku"],"part":p["part"].split(" | ")[-1],"joint":p["joint_number"],"rear_envelope":p["intersects_rear_vertex_Z_envelope"]} for p in s["projected_body_intersections"]],"minimum_vertical_envelope_gap_mm":s["minimum_vertical_body_envelope_separation_mm"]} for s in screens],"qualification":report["qualification"]},indent=2))
