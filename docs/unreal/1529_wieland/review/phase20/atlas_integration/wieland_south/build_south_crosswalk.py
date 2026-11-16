"""Read-only source reconciliation for the Schiller-to-Burton N Wieland block.

Writes derived schedules exclusively beside this script. Does not import or contact Unreal,
alter the downloaded atlas, or reinterpret city footprints as certified 2026 buildings.
"""

from collections import Counter
import csv
from datetime import date
import hashlib
import json
import math
from pathlib import Path
from statistics import linear_regression, mean


HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
ATLAS = Path(
    r"C:\Users\cowey\Downloads\Wieland + Wells — Façade Atlas _ Agent Handoff-20261116T023622Z-1-001"
    r"\Wieland + Wells — Façade Atlas _ Agent Handoff"
)
GIS_FILE = ATLAS / "research/gis/coverage_inventory.csv"
COLLECTOR = ATLAS / "research/wieland_south"
COUNTY_FILE = PROJECT / "review/phase20/nearby_detail/building_evidence.csv"
IMPORT_RECEIPT = PROJECT / "review/phase20/nearby_detail/importfacade_records.jsonl"


def read_csv(path):
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, records, fields):
    with path.open("w", encoding="utf-8", newline="") as stream:
        w = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(records)


def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def n(value):
    return float(value) if value not in (None, "") else None


gis_all = read_csv(GIS_FILE)
gis_south = [
    g for g in gis_all if g["street"] == "N Wieland St" and g["block"] == "1400-1499"
]
assert len(gis_south) == 37, f"Expected 37 City candidate footprints; found {len(gis_south)}"
assert len({g["building_footprint_id"] for g in gis_south}) == 37
county_all = read_csv(COUNTY_FILE)
by_county = {c["county_id"]: c for c in county_all}
by_gis = {g["inventory_id"]: g for g in gis_all}

# Independent address matches between City GIS footprints and the archived county/UE
# building evidence. These calibrate only a *provisional centroid location crosswalk*;
# address matches do not establish identical physical footprint boundaries.
anchors = {
    "W-GIS-026": "786973",  # 1434-1436
    "W-GIS-027": "786720",  # 1438
    "W-GIS-028": "786497",  # 1442
    "W-GIS-029": "786247",  # 1444
    "W-GIS-030": "786257",  # 1445, east street side
    "W-GIS-031": "786005",  # 1446
    "W-GIS-032": "785705",  # 1448
    "W-GIS-033": "785423",  # 1452
    "W-GIS-034": "785141",  # 1454
    "W-GIS-035": "784881",  # 1456
    "W-GIS-038": "784304",  # 1500, north block boundary calibration only
    "W-GIS-041": "783964",  # 1503, north block calibration only
}
for gid, cid in anchors.items():
    assert gid in by_gis and cid in by_county, f"Missing anchor {gid} -> {cid}"

# Feet / geographic degree are fitted to 12 observed address-correspondence pairs;
# the small local corridor permits an empirical planar approximation. This is NOT
# a survey coordinate transform or parcel boundary match.
fit_x = linear_regression(
    [n(by_gis[gid]["footprint_centroid_lon"]) for gid in anchors],
    [n(by_county[cid]["centroid_east_ft"]) for cid in anchors.values()],
)
fit_y = linear_regression(
    [n(by_gis[gid]["footprint_centroid_lat"]) for gid in anchors],
    [n(by_county[cid]["centroid_north_ft"]) for cid in anchors.values()],
)


def county_estimate(g):
    return (
        fit_x.slope * n(g["footprint_centroid_lon"]) + fit_x.intercept,
        fit_y.slope * n(g["footprint_centroid_lat"]) + fit_y.intercept,
    )


errors = []
for gid, cid in anchors.items():
    x, y = county_estimate(by_gis[gid])
    c = by_county[cid]
    errors.append(math.hypot(x - n(c["centroid_east_ft"]), y - n(c["centroid_north_ft"])) * .3048)
fit_rms_m = math.sqrt(mean([e * e for e in errors]))
fit_max_m = max(errors)

# Asset and actor identities are read from the *saved import receipts*; they are
# never guessed from a naming convention or asserted to be currently visible.
imported = {}
with IMPORT_RECEIPT.open("r", encoding="utf-8") as stream:
    for line in stream:
        if line.strip():
            d = json.loads(line)
            imported[d["county_id"]] = d

downloads = read_csv(COLLECTOR / "downloads_raw.csv")
sources = []
for d in downloads:
    file_path = COLLECTOR / "images" / d["filename"]
    actual_hash = sha256_file(file_path) if file_path.is_file() else ""
    sources.append({
        "source_address": d["address"],
        "file_name_at_private_atlas": d["filename"],
        "sha256_archive_claim": d["sha256"],
        "sha256_verified": actual_hash,
        "hash_check": "PASS" if actual_hash == d["sha256"] else "FAIL_OR_MISSING",
        "width_px": d["width"],
        "height_px": d["height"],
        "capture_date": d["photo_date"],
        "publication_date": "unknown unless independently documented in report.md",
        "source_page_url": d["source_page"],
        "original_source_image_url": d["image_url"],
        "photo_rights": d["rights"],
        "source_role": "private candidate; no redistribution or texture use",
    })
write_csv(HERE / "source_image_receipts.csv", sources, list(sources[0].keys()))

manifest = read_csv(COLLECTOR / "manifest.csv")
photo_by_address = {m["address"].split(" ")[0]: m for m in manifest}

# Visual observations from inspecting the *original downloaded images* on 15 Nov.
# These are not dimensions, current-condition certification or independent licenses.
photo_detail = {
    "1438": {
        "observed": "Three upper residential window tiers above street-level garage; narrow red brick, cream stone plinth/bands/corner returns, black metal windows and central stacked guard rails, shaped upper brick parapet; number 1438 legible",
        "limits": "Camera mostly frontal; tree branch occlusion near upper openings; apparent floor count excludes garage; date unknown",
        "geometry": "Fit three horizontal stone courses/plinth to existing measured floor datums; three repeated window axes, dark narrow frames; central projecting guards at upper tiers; retain measured roof/top, verify shallow upper parapet outline against another view",
        "material": "Terracotta-red brick running bond candidate; pale limestone-like belt courses and corner quoin/stone expression; black steel rails and dark fenestration; require real-scale seamless diffuse maps",
        "priority": "PHOTO-CANDIDATE / address visible; condition and rights hold",
    },
    "1446": {
        "observed": "Pale planar stone or stucco exterior; three regular vertical window axes over raised left-hand entry and broad garage door; substantial front stairs, black rooftop/terrace rail; number 1446 visible",
        "limits": "Only 450x300 with large black side bars, roof railing and stairs appear but no measurable relief/depth; photo date unknown",
        "geometry": "Keep measured facade width/top; align 3-window modules to floor levels; model left raised entry and guard/stair only after footprint and sidewalk elevation crosscheck; place parapet rail conservatively",
        "material": "Warm off-white smooth masonry/stucco or honed stone finish candidate; charcoal window/rail; no synthetic stone relief without detail photo",
        "priority": "PHOTO-CANDIDATE / low-res; condition and rights hold",
    },
    "1448": {
        "observed": "Number 1448 legible on red-brick central townhouse; triplet of ground-residential arched windows over sunken garage, broad stone pier/band system, raised recessed door at right, white vertical multi-pane windows, central arched attic/parapet composition",
        "limits": "Composite view includes neighbors 1446 and 1452 and tree over top; lower garage and upper roof are visible but exact parapet crest is obscured; capture date unknown",
        "geometry": "Isolate central 1448 footprint; three true arched lower windows with stone surrounds, recessed entry to right via raised stair, upper rectilinear punched openings, shaped masonry parapet within measured height; do not borrow neighboring facades",
        "material": "Muted red brick with pale limestone lintels/bands/arches and pale garage; dark front rail; white window divisions; seamless diffuse and relief only for verified masonry patterns",
        "priority": "PHOTO-CANDIDATE / strong address visual; condition and rights hold",
    },
    "1454": {
        "observed": "Listing shows brick side/rear-like raised garage and exterior stair; street orientation not proven",
        "limits": "Potential rear/driveway elevation; unsuitable to control street-front opening positions",
        "geometry": "No street-front changes from this image; retain existing measured UE outline and request street-facing view",
        "material": "No street-front material recolor supported",
        "priority": "REAR-ORIENTATION-HOLD",
    },
    "1456": {
        "observed": "Available images are rooftop/terrace and rear garage perspectives",
        "limits": "No verified street front shown",
        "geometry": "Retain measured UE outline; do not map rear balcony/garage to primary frontage",
        "material": "No facade-specific recolor supported",
        "priority": "REAR-ONLY-HOLD",
    },
    "1458": {
        "observed": "2021 permit reporting identifies prior house slated for demolition; 2025-2026 sources show completed new 1500 address project north of Burton",
        "limits": "The two 1458 City polygons are from 2025 and may be obsolete; no dated whole-site demolition verification or county parcel overlap supplied",
        "geometry": "Hold any 1458 replacement/deletion. Confirm 308335/308344 versus 1500 GIS 308125 and existing county assets by parcel and contemporary field photo before changing options",
        "material": "No reuse of old 1458 house or 2020-2022 proposed facade materials",
        "priority": "DEMOLITION / BOUNDARY-IDENTITY-HOLD",
    },
}

crosswalk = []
for g in gis_south:
    gid = g["inventory_id"]
    addr = g["street_address_label"]
    street_number = addr.split(" ")[0].split("-")[0]
    px, py = county_estimate(g)
    nearest = sorted(
        (
            (math.hypot(px - n(c["centroid_east_ft"]), py - n(c["centroid_north_ft"])) * .3048, c)
            for c in county_all if n(c["centroid_east_ft"]) is not None and n(c["centroid_north_ft"]) is not None
        ),
        key=lambda item: item[0],
    )
    near_dist, nearest_county = nearest[0]
    anchor_county = anchors.get(gid)
    if anchor_county:
        matched_county = by_county[anchor_county]
        match_distance = math.hypot(
            px - n(matched_county["centroid_east_ft"]),
            py - n(matched_county["centroid_north_ft"]),
        ) * .3048
        match = "ADDRESS_ANCHOR_AND_SPATIAL_CANDIDATE"
    elif near_dist <= 9.0 and nearest_county.get("address", "").split(" ")[0] == street_number:
        matched_county = nearest_county
        match_distance = near_dist
        match = "SPATIAL_PROVISIONAL_UNVALIDATED"
    elif near_dist <= 9.0:
        matched_county = None
        match_distance = near_dist
        match = "NEAR_DIFFERENT_ADDRESS_NO_JOIN"
    else:
        matched_county = None
        match_distance = near_dist
        match = "NO_SAFE_MATCH"

    cid = matched_county["county_id"] if matched_county else ""
    imported_rec = imported.get(cid, {})
    m = photo_by_address.get(street_number, {})
    d = photo_detail.get(street_number, {})
    primary_photo = m.get("primary_image", "")
    photo_hash = ""
    if primary_photo:
        p = COLLECTOR / primary_photo
        photo_hash = sha256_file(p) if p.is_file() else "MISSING"
    generic = "Retain current measured mass/top and footprint; review existing UE actor against City polygon; infer generic urban frontage only within owner's approved presentation scope and label unsupported detail; no address-specific front changes without verified photo"
    if street_number == "1401":
        generic = "One of 25 City records labeled 1401; identify individual physical unit, private court/street edge and native actor before any modifications. Retain measured mass. No unverified decorative duplication across 25 records"
    crosswalk.append({
        "provisional_spatial_row_id": "WS-SOUTH-" + g["building_footprint_id"],
        "city_inventory_id": gid,
        "city_footprint_id": g["building_footprint_id"],
        "address_alias_2025": addr,
        "side_derived_from_parity": g["side_of_street"],
        "city_footprint_centroid_lat": g["footprint_centroid_lat"],
        "city_footprint_centroid_lon": g["footprint_centroid_lon"],
        "city_footprint_area_m2": g["approx_footprint_area_m2"],
        "city_footprint_bbox_west_lon": g["bbox_west_lon"],
        "city_footprint_bbox_east_lon": g["bbox_east_lon"],
        "city_footprint_bbox_south_lat": g["bbox_south_lat"],
        "city_footprint_bbox_north_lat": g["bbox_north_lat"],
        "city_proximity_class": g["spatial_candidate_screen"],
        "county_ue_candidate_id": cid,
        "county_source_address": matched_county.get("address", "") if matched_county else "",
        "county_source_easting_ft": matched_county.get("centroid_east_ft", "") if matched_county else "",
        "county_source_northing_ft": matched_county.get("centroid_north_ft", "") if matched_county else "",
        "county_candidate_distance_m": f"{match_distance:.2f}",
        "join_status": match,
        "existing_ue_actor_from_import_receipt": imported_rec.get("actor", ""),
        "existing_ue_asset_from_import_receipt": imported_rec.get("asset", ""),
        "existing_ue_receipt_visibility_at_import": str(imported_rec.get("visible", "")),
        "existing_ue_measured_top_cm": imported_rec.get("measured_top_cm", ""),
        "existing_ue_procedural_window_count": imported_rec.get("windows", ""),
        "existing_ue_procedural_door_count": imported_rec.get("doors", ""),
        "existing_ue_receipt_triangle_count": imported_rec.get("triangles", ""),
        "source_photo_local_relative_to_atlas": primary_photo,
        "source_photo_sha256": photo_hash,
        "source_photo_capture_date": "unknown",
        "source_photo_publication_date": "unknown (see original listing/article)",
        "source_photo_rights": "uncleared; internal factual review only",
        "source_image_visible_extent": d.get("observed", "no verified current front-view photograph"),
        "source_photo_limits": d.get("limits", "no verified exterior; GIS and model geometry are not photos"),
        "geometry_recipe_for_prime": d.get("geometry", generic),
        "material_recipe_for_prime": d.get("material", "Hold facade-specific cladding; retain tested diffuse-bound seamless current material and label assumptions"),
        "qc_action": d.get("priority", "NO_CURRENT_PHOTO; identity and geometry fit required"),
        "ownership_and_condition": (
            "SOUTH; 1458/1500 boundary and demolition identity to be ruled by role2"
            if street_number == "1458"
            else "SOUTH; physical frontage and Nov-2026 condition unverified"
        ),
        "stable_physical_building_id": "PENDING_ROLE2_IDENTITY",
        "parcel_pin": "PENDING_ROLE2_PARCEL",
        "implementation_state": "OFFLINE_RECOMMENDATION_ONLY_NO_UE_EDIT",
    })

nonunique = Counter(x["county_ue_candidate_id"] for x in crosswalk if x["county_ue_candidate_id"])
for row in crosswalk:
    if row["county_ue_candidate_id"] and nonunique[row["county_ue_candidate_id"]] > 1:
        row["join_status"] += "; MULTIPLE_CITY_FOOTPRINTS_TO_SAME_COUNTY_CANDIDATE"
    if row["address_alias_2025"].startswith("1458 "):
        row["join_status"] += "; 1458_ADDRESS_MAY_BE_SUPERSEDED_BY_1500_ACROSS_BURTON"

write_csv(HERE / "south_building_crosswalk_and_recipes.csv", crosswalk, list(crosswalk[0].keys()))

validation = {
    "generated": str(date.today()),
    "zone": "N Wieland, W Schiller St to W Burton Pl; both sides; 1400-1499 GIS label",
    "city_gis_snapshot": "City building footprints updated 2025-06-12",
    "gis_footprint_rows": len(gis_south),
    "gis_1401_repeated_address_rows": sum(r["address_alias_2025"].startswith("1401 ") for r in crosswalk),
    "gis_1458_rows": sum(r["address_alias_2025"].startswith("1458 ") for r in crosswalk),
    "source_image_receipt_rows": len(sources),
    "source_images_hash_pass": sum(d["hash_check"] == "PASS" for d in sources),
    "source_images_hash_fail": sum(d["hash_check"] != "PASS" for d in sources),
    "county_address_anchor_pairs": len(anchors),
    "empirical_fit_rms_m": round(fit_rms_m, 3),
    "empirical_fit_max_m": round(fit_max_m, 3),
    "city_rows_with_provisional_ue_candidate": sum(bool(x["county_ue_candidate_id"]) for x in crosswalk),
    "unique_county_ue_candidates": len(nonunique),
    "city_rows_without_safe_county_candidate": sum(not x["county_ue_candidate_id"] for x in crosswalk),
    "duplicate_nearest_ue_candidate_ids": {k: v for k, v in nonunique.items() if v > 1},
    "verified_2026_physical_frontage_count": None,
    "source_photo_rights_cleared_count": 0,
    "unreal_editor_calls": 0,
    "interpretation": "Centroid distance is not parcel identity or verified 2026 frontage; import receipt visibility is initial import state, not current model state; current scene snapshot and role2 crosswalk required",
}
(HERE / "crosswalk_validation.json").write_text(json.dumps(validation, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps(validation, indent=2))
