"""Read-only source joining for the Schiller-to-Burton Wells frontage.

All source datasets and Unreal exports are read-only. Output CSVs are written
only beside this script, under the worker-6 exclusive wells_south directory.
This is a candidate/receipt crosswalk, NOT a certified physical-building map.
"""

from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
INTEGRATION = HERE.parent
PHASE20 = INTEGRATION.parent
ATLAS = Path(
    "C:/Users/cowey/Downloads/"
    "Wieland + Wells — Façade Atlas _ Agent Handoff-20261116T023622Z-1-001/"
    "Wieland + Wells — Façade Atlas _ Agent Handoff/research"
)


def rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def out(path: Path, fields: list[str], records: list[dict[str, object]]) -> None:
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)


def numbered(address: str) -> tuple[int, int] | None:
    match = re.match(r"\s*(\d{4})(?:\s*[-–]\s*(\d{4}))?", address)
    if not match:
        return None
    a = int(match.group(1))
    b = int(match.group(2) or a)
    return a, b


def candidate_matches(gis: dict, county: list[dict]) -> tuple[list[dict], str]:
    a = int(gis["primary_from"])
    b = int(gis["primary_to"])
    matches = []
    for item in county:
        interval = numbered(item["address"])
        if interval and not (interval[1] < a or interval[0] > b):
            matches.append(item)
    if a == 1411 and b == 1411:
        rear = "REAR" in gis["footprint_metadata"].upper()
        matches = [x for x in matches if (x["band"] != "0") == rear]
        return matches, "rear versus principal footprint distinguished by City REAR metadata and county band; confirm spatially"
    if a == 1440:
        return matches, "14 individual City townhouse footprints; county 786504 is an aggregate actor, not a verified common street facade"
    if len(matches) > 1:
        return matches, "multiple county features share primary address/range; actual physical ownership not resolved"
    if len(matches) == 0:
        return matches, "City address lacks exact county source-address match; do not assign by nearest house number"
    return matches, "exact address/range candidate only; City/county polygon overlay still required"


def main() -> None:
    gis_all = rows(ATLAS / "gis/coverage_inventory.csv")
    gis = [
        x for x in gis_all
        if x["street"] == "N Wells St" and x["block"] == "1400-1499"
    ]
    county_all = rows(PHASE20 / "nearby_detail/building_evidence.csv")
    county = [
        x for x in county_all
        if "wells" in x["address"].lower()
        and numbered(x["address"])
        and 1400 <= numbered(x["address"])[0] < 1500
    ]
    snapshot = json.loads((INTEGRATION / "ue_snapshot_20261115.json").read_text(encoding="utf-8"))
    actors = {a.get("label", ""): a for a in snapshot["actors"]}

    crosswalk = []
    city_by_county = defaultdict(set)
    for item in gis:
        matches, explanation = candidate_matches(item, county)
        for x in matches:
            city_by_county[x["county_id"]].add(item["building_footprint_id"])
        crosswalk.append({
            "candidate_city_inventory_id": item["inventory_id"],
            "city_building_footprint_id": item["building_footprint_id"],
            "address": item["street_address_label"],
            "side": item["side_of_street"],
            "city_stories_metadata": re.search(r"stories=([^;]*)", item["footprint_metadata"]).group(1),
            "city_built_year_metadata": re.search(r"built=([^;]*)", item["footprint_metadata"]).group(1),
            "city_approx_footprint_area_m2": item["approx_footprint_area_m2"],
            "city_centroid_lat": item["footprint_centroid_lat"],
            "city_centroid_lon": item["footprint_centroid_lon"],
            "approx_axis_gap_m_not_survey": item["approx_min_street_axis_gap_m"],
            "gis_screen": item["spatial_candidate_screen"],
            "matched_county_candidates": "|".join(x["county_id"] for x in matches),
            "matched_unreal_actor_candidates": "|".join("NDF_"+x["county_id"] for x in matches),
            "source_city_feature_url": item["source_feature_url"],
            "city_geometry_dataset_date": "2025-06-12",
            "source_match_status": "PROVISIONAL",
            "crosswalk_note": explanation,
        })

    receipts = []
    for item in county:
        label = "NDF_" + item["county_id"]
        actor = actors.get(label)
        component = actor["components"][0] if actor and actor.get("components") else {}
        loc = actor.get("loc", [None, None, None]) if actor else [None, None, None]
        receipts.append({
            "candidate_id": "WS-C" + item["county_id"],
            "physical_id_status": "NOT YET CERTIFIED - identity worker to adjudicate",
            "county_id": item["county_id"],
            "source_address": item["address"],
            "side": "west" if int(numbered(item["address"])[0]) % 2 == 0 else "east",
            "city_footprint_candidate_ids": "|".join(sorted(city_by_county[item["county_id"]])),
            "county_source_ground_ft": item["ground_ft"],
            "county_source_max_point_ft_not_verified_roof": item["max_point_ft"],
            "county_source_storeys": item["storeys"],
            "county_source_wall_material": item["wall_material"],
            "county_source_roof_shape": item["roof_shape"],
            "county_source_centroid_east_ft": item["centroid_east_ft"],
            "county_source_centroid_north_ft": item["centroid_north_ft"],
            "prior_detail_available": item["earlier_detail_available"],
            "active_extension_target": item["active_extension_target"],
            "ue_actor_label": label if actor else "MISSING",
            "ue_actor_path": actor.get("path", "") if actor else "",
            "ue_mesh_asset": component.get("mesh", ""),
            "ue_loc_x_cm": loc[0],
            "ue_loc_y_cm": loc[1],
            "ue_loc_z_cm": loc[2],
            "ue_hidden": actor.get("editor_hidden", "") if actor else "",
            "ue_component_visible": component.get("visible", "") ,
            "ue_materials": "|".join(component.get("materials", [])),
            "ue_snapshot_time_utc": snapshot.get("utc", ""),
            "measurement_qualification": "county ground/max are offline evidence; max point may be canopy/roof artifact; actor loc is UE transform, not dimensions",
        })

    out(HERE / "city_to_county_candidate_crosswalk.csv", list(crosswalk[0]), crosswalk)
    out(HERE / "ue_existing_actor_receipts.csv", list(receipts[0]), receipts)
    missing = [x["candidate_id"] for x in receipts if x["ue_actor_label"] == "MISSING"]
    totals = Counter(x["side"] for x in crosswalk)
    print(json.dumps({
        "city_1400_block_rows": len(crosswalk),
        "city_side_counts": dict(totals),
        "county_address_candidate_rows": len(receipts),
        "city_1440_rows": sum(x["address"] == "1440 N Wells St" for x in crosswalk),
        "missing_unreal_actors": missing,
        "snapshot_utc": snapshot.get("utc", ""),
        "output_files": ["city_to_county_candidate_crosswalk.csv", "ue_existing_actor_receipts.csv"],
    }, indent=2))


if __name__ == "__main__":
    main()
