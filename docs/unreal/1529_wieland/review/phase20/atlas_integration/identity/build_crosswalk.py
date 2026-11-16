#!/usr/bin/env python3
"""Read-only source reconciliation for the 1529 Wieland facade-atlas handoff.

Outputs stay beside this script. No Unreal, network, photo copying or source edits.
The City 2025 footprint ID is a stable *candidate* key, not proof of a unique
physical facade or of its actual existence on 2026-11-15.
"""
from __future__ import annotations

import collections
import csv
import hashlib
import json
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[3]
ATLAS = Path(
    "C:/Users/cowey/Downloads/"
    "Wieland + Wells — Façade Atlas _ Agent Handoff-20261116T023622Z-1-001/"
    "Wieland + Wells — Façade Atlas _ Agent Handoff"
)
SRC_GIS = ATLAS / "research/gis/coverage_inventory.csv"
SRC_ATLAS = ATLAS / "research/layout/atlas.internal.json"
UE_SNAPSHOT = HERE.parent / "ue_snapshot_20261115.json"
COUNTY_EVIDENCE = PROJECT / "review/phase20/nearby_detail/building_evidence.csv"
COUNTY_SCOPE = PROJECT / "review/phase20/nearby_detail/building_scope.csv"
SOURCE_REVIEW = PROJECT / "review/phase20/nearby_detail/model_finish_status.json"
AS_OF = "2026-11-15"
CITY_DATA_DATE = "2025-06-12"
COUNTY_DATA_DATE = "2022"
SITE_PIN = {"305926": "17-04-203-011-0000", "815230": "17-04-203-010-0000"}
KNOWN_MATCH = {"306143": "781632", "305926": "781331", "815230": "781075", "815229": "780226"}
KNOWN_REASONS = {
    "306143": "1525 south immediate neighbor; older Phase 4/SITE_MODEL_AUDIT and County 2022 footprint",
    "305926": "old 1527 shell on southern project parcel; historic geometry held",
    "815230": "old 1531 shell on northern project parcel; historic geometry held",
    "815229": "one continuous 1533-1537 north immediate neighbor frontage",
}
COLLECTORS = {
    "N Wieland:1400": ATLAS / "research/wieland_south/manifest.csv",
    "N Wieland:1500": ATLAS / "research/wieland_north/manifest.csv",
    "N Wells:1400": ATLAS / "research/wells_south/manifest.csv",
    "N Wells:1500": ATLAS / "research/wells_north/manifest.csv",
}
HOLD_OVERRIDES = {
    ("N Wieland", "1500 N Wieland St"): ("REPLACED_BUILT_2025", "2025 construction reported; 2026 lease/listing, original 1458 image superseded", "medium"),
    ("N Wieland", "1525 N Wieland St"): ("NEIGHBOR_PRESENT_AUG2026", "August 2026 owner-facing scene-review source; current Nov facade still unverified", "medium"),
    ("N Wieland", "1527 N Wieland St"): ("DEMO_OUTCOME_UNKNOWN", "permit B101082080 issued 2026-06-02; notices and NESHAP inspections Jul 2026; no final removal proof", "high hold"),
    ("N Wieland", "1531 N Wieland St"): ("DEMO_OUTCOME_UNKNOWN", "permit B101082082 issued 2026-06-23; no DOB final or post-permit field image", "high hold"),
    ("N Wieland", "1533-1537 N Wieland St"): ("NEIGHBOR_PRESENT_AUG2026", "August 2026 reference photo/model review; 2026-11 capture date unknown", "medium"),
    ("N Wieland", "1524-1530 N Wieland St"): ("OUTDATED_FOOTPRINT_AND_EXCLUSION_CROP_HOLD", "2025 City polygon overlaps 1529 atlas-exclusion address range; 1526-28 W8 Old Town 2022 construction image", "high hold"),
    ("N Wells", "1446 N Wells St"): ("FIRE_REPAIR_CURRENT_FACADE_UNVERIFIED", "2024-01-30 major fire; 2024-02-08 permit #101040807 masonry repairs; no dated restored facade", "high hold"),
    ("N Wells", "1512 N Wells St"): ("2019_HISTORICAL_PHOTO_ONLY", "Forbes The Spice House source published 2019-11-25; 2026 appearance not confirmed", "high hold"),
    ("N Wells", "1529 N Wells St"): ("FULL_HEIGHT_PHOTO_GAP", "2026-06-15 Resy describes Gavroche black garage doors; full exterior photo unavailable", "high hold"),
    ("N Wells", "1531 N Wells St"): ("FULL_HEIGHT_PHOTO_GAP", "Kamehachi/A Red Orchid Theatre same 1531 street address; upper elevation unverified", "high hold"),
    ("N Wells", "1539 N Wells St"): ("HISTORIC_FRONT_REAR_ADDITION_HOLD", "2025-07-25 renovation permits rear addition; original Wells front to be retained", "medium"),
    ("N Wells", "1541 N Wells St"): ("MARKETING_RENDER_ONLY", "2023 brokerage material shows possible future facade upgrade, not current built state", "high hold"),
    ("N Wells", "1542 N Wells St"): ("REDEVELOPMENT_OUTCOME_UNKNOWN", "2023 demolition/development proposal; no dated 2026 completion photograph", "high hold"),
    ("N Wells", "1553 N Wells St"): ("NEW_BUILD_CITY_GIS_MISMATCH", "2026 leasing image modern red-brick facade, 2025 City polygon may be outdated outdoor-market tag", "high hold"),
    ("N Wells", "1562 N Wells St"): ("SOURCE_2024_NOT_NOV2026", "2024-09-18 Foxtrot press/photo publication; actual capture and 2026 storefront unverified", "medium"),
}

# Primary evidence is the named report or receipt, with published dates
# distinguished from actual exposure/site-inspection dates.
CASE_SPECS = [
    ("ID01", "N Wieland", 1525, 1525, "EAST",
     "1525 actual southern adjoining house", "2026-08 (project source review); 2022 scan",
     "Identity fixed: City306143 / County781632; detailed R15; measured roof. Verify site appearance and facade openings",
     "SITE_MODEL_AUDIT.md; review/phase20/nearby_detail/neighbours/audit_source.json", "HIGH identity / MEDIUM current"),
    ("ID02", "N Wieland", 1527, 1527, "EAST",
     "Old 1527 on south project PIN", "2026-06-02 permit B101082080; 2026-07 NESHAP checks",
     "Keep 2022 County781331 hidden as historical; demolition permit and environmental checks never certify physical removal",
     "research/wieland_south/demolition_status_addendum.md; phase2_results.md", "HIGH historical identity / UNKNOWN removal"),
    ("ID03", "N Wieland", 1529, 1529, "EAST",
     "Designed project 1529 excluded from atlas photos only", "2025-08-20 survey; 2026-11-15 UE snapshot",
     "Preserve subject design and two parcels; NO facade photo on atlas; do not conflate Wells 1529",
     "PLAN.md; phase2_results.md; review/phase20/atlas_integration/ue_snapshot_20261115.json", "HIGH site identity"),
    ("ID04", "N Wieland", 1531, 1531, "EAST",
     "Old 1531 on north project PIN", "2026-06-23 permit B101082082; milestone 2026-10-28",
     "Keep 2022 County781075 hidden as historical; 'complete' permit milestone is not verified wall removal",
     "research/wieland_north/demolition_status_addendum.md; phase2_results.md", "HIGH historical identity / UNKNOWN removal"),
    ("ID05", "N Wieland", 1533, 1537, "EAST",
     "One shared north adjoining brick and stone frontage", "2026-08 project review; photo capture UNKNOWN",
     "Group City815229 / County780226; use visible R15 copies and source arcade; avoid 3 independent house shells",
     "research/wieland_north/report.md; neighbours/refit_opaque.json; photo_qa/report.md", "HIGH grouped identity / MEDIUM current"),
    ("ID06", "N Wieland", 1524, 1530, "WEST",
     "Modern W8 Old Town versus old range polygon and central exclusion", "2022-11-08 construction photo",
     "City305968 range overlaps 1529 label but is WEST across street; isolate valid modern 1526-28 building and 1529 photo exclusion; new photo needed",
     "research/gis/boundary_report.md; research/wieland_north/report.md", "MEDIUM geometry / LOW Nov current"),
    ("ID07", "N Wieland", 1458, 1500, "WEST",
     "Redevelopment/replacement at 1458 and 1500", "2021 demolition approval; 2025 new structure; 2026 listing",
     "Old home images superseded; join newest built building face and correct cross-Burton block ownership by footprint",
     "research/wieland_south/report.md; research/gis/boundary_report.md", "LOW address grouping"),
    ("ID08", "N Wieland", 1547, 1547, "EAST",
     "Construction/current built form unresolved", "2026-11-15 research checkpoint",
     "No inference of completion from permit/listing; require current dated site frontage",
     "research/wieland_north/report.md", "LOW current"),
    ("ID09", "N Wieland", 1401, 1401, "EAST",
     "25 separate City polygons share 1401 primary label", "City footprint 2025-06-12",
     "Separate frontage and courtyard/rear components before asserting physical building count; no address-based bulk merge",
     "research/gis/boundary_report.md", "LOW uniqueness"),
    ("ID10", "N Wells", 1440, 1440, "WEST",
     "14 City polygons share 1440 primary label", "City footprint 2025-06-12",
     "Identify actual public street-facing envelopes, separate interior/courtyard structures",
     "research/gis/boundary_report.md", "LOW uniqueness"),
    ("ID11", "N Wells", 1446, 1446, "WEST",
     "2024 severe fire and facade masonry repair", "2024-01-30 fire; 2024-02-08 permit 101040807",
     "Post-fire rebuilt elevation details not documented by dated full-front photo; do not reuse 2023 upper facade blindly",
     "research/wells_south/report.md", "HIGH incident / LOW 2026 appearance"),
    ("ID12", "N Wells", 1512, 1512, "WEST",
     "Historic 2019 Spice House storefront", "2019-11-25 publication; actual capture UNKNOWN",
     "Current store operation is not proof of unchanged exterior; atlas image historical only",
     "research/wells_south/report.md; research/photo_qa/report.md", "HIGH source age / LOW current"),
    ("ID13", "N Wells", 1520, 1532, "WEST",
     "Redevelopment assembly, 1520 surviving in 2024", "2024-02 proposal; 2026-05-01 demo permit; 2026-10-28 inspections",
     "Individually identify physically standing/demolished 1520-1532 frontages; do not substitute Duke of Wells hotel rendering",
     "research/wells_south/report.md; research/gis/boundary_report.md", "HIGH permit / UNKNOWN field"),
    ("ID14", "N Wells", 1529, 1529, "EAST",
     "Gavroche authentic storefront, full elevation gap", "2026-06-15 Resy article, photo capture UNKNOWN",
     "IN atlas scope; City815255; do not equate with excluded 1529 Wieland; full height photo required",
     "research/wells_south/report.md; research/wells_north/report.md", "HIGH address / LOW facade"),
    ("ID15", "N Wells", 1531, 1531, "EAST",
     "Kamehachi / Red Orchid / BATSU tenant aliases", "2026-11-15 current research",
     "City815254 separate footprint from 1529 City815255; whether the two form one continuous architectural frontage is unresolved",
     "research/wells_north/report.md; research/gis/boundary_report.md", "HIGH source city IDs / LOW frontage split"),
    ("ID16", "N Wells", 1539, 1539, "EAST",
     "Original 1896 greystone facade / proposed 2025 rear addition", "2025-07-25 permit reporting",
     "Retain original existing Wells front; do not depict planned new rear addition as finished",
     "research/wells_north/report.md", "MEDIUM front identity / UNKNOWN rear"),
    ("ID17", "N Wells", 1541, 1541, "EAST",
     "Broker future facade renderings", "2023 LoopNet publication",
     "Do not use marketing render as existing building photo; document current stone/brick only from actual photo",
     "research/wells_north/report.md", "LOW current"),
    ("ID18", "N Wells", 1542, 1542, "WEST",
     "Demolition/development proposal", "2023-06-26 proposal",
     "Need 2026 dated street photo before replacing old one-/two-story existing geometry",
     "research/wells_north/report.md", "LOW current"),
    ("ID19", "N Wells", 1548, 1548, "WEST",
     "Zanies available marquee/storefront only", "Photo capture UNKNOWN; press/date uncertain",
     "Do not infer complete upper facade from the cropped night storefront photo",
     "research/wells_north/report.md", "HIGH tenant / LOW facade"),
    ("ID20", "N Wells", 1550, 1550, "WEST",
     "Up Down Cigar available cropped night storefront", "2023-04 upload, photo day UNKNOWN",
     "Do not derive upper stories and parapet from the cropped storefront image",
     "research/wells_north/report.md", "HIGH storefront / LOW full facade"),
    ("ID21", "N Wells", 1553, 1555, "EAST",
     "Contemporary brick mixed use / older City polygon conflict", "Modern building listing; City geometry 2025-06-12",
     "City304298 tagged outdoor market does not match observed newer building; obtain current parcel footprint",
     "research/gis/boundary_report.md; research/photo_qa/report.md", "HIGH mismatch / LOW spatial join"),
    ("ID22", "N Wells", 1559, 1563, "EAST",
     "1561-1563 + W North Avenue 163-165 corner multi-tenant property", "Broker photo capture UNKNOWN",
     "Property grouping and adjoining 1559 liquor frontage may differ; separate one property from each architectural segment",
     "research/wells_north/report.md; research/layout/atlas.internal.json", "MEDIUM property / LOW full segmentation"),
    ("ID23", "N Wells", 1562, 1562, "WEST",
     "Foxtrot one-story frontage", "2024-09-18 press publication; capture UNKNOWN",
     "High-resolution photo exists internally; do not claim November 2026 unchanged condition or republication rights",
     "research/wells_north/report.md", "HIGH photo subject / LOW current"),
    ("ID24", "N Wells", 1615, 1615, "EAST",
     "Outside northern atlas boundary", "1972 archival footage",
     "North of W North Avenue; exclude from current two-block atlas and do not use 1972 picture as current",
     "research/gis/boundary_report.md; research/photo_qa/report.md", "HIGH out-of-scope"),
    ("ID25", "N Wieland", 1543, 1543, "EAST",
     "Source photo W-1543 has no matching City 2025 primary street address", "2026-11-15 atlas research",
     "Do not assign it to nearby City 1541 or 1545 solely by numbering; match frontage and parcel geometry",
     "research/layout/atlas.internal.json; research/gis/coverage_inventory.csv", "HIGH unresolved atlas-GIS join"),
]


def csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(filename: str, rows: list[dict], cols: list[str]) -> None:
    with (HERE / filename).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def spans(raw: str) -> tuple[int | None, int | None]:
    text = str(raw or "").replace("â€“", "-").replace("–", "-").replace("—", "-")
    m = re.search(r"(?<!\d)(1[45]\d{2})(?:\s*-\s*(1[45]\d{2}))?", text)
    if not m:
        return None, None
    return int(m.group(1)), int(m.group(2) or m.group(1))


def overlaps(a: tuple[int | None, int | None], b: tuple[int | None, int | None]) -> bool:
    if a[0] is None or b[0] is None:
        return False
    return max(a[0], b[0]) <= min(a[1], b[1])


def street_tag(street: str) -> str:
    return "W" if "Wieland" in street else "S"


def side_tag(side: str) -> str:
    return "E" if side.lower() == "east" else "W"


def region(street: str, block: str) -> str:
    return ("WIELAND" if "Wieland" in street else "WELLS") + ("_SOUTH" if block.startswith("1400") else "_NORTH")


def hash_existing_photo(relative: str | None) -> tuple[str, str]:
    if not relative:
        return "", ""
    candidate = (ATLAS / "research/layout" / relative).resolve()
    if not candidate.is_relative_to(ATLAS):
        return "", "UNSAFE_OUTSIDE_ATLAS"
    if not candidate.is_file():
        return "", "NOT_PRESENT"
    h = hashlib.sha256()
    with candidate.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest(), "PRESENT_READ_ONLY_HASH"


def collect_alias_records(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    out = []
    for row in csv_rows(path):
        raw_addr = row.get("address") or row.get("building") or ""
        span = spans(raw_addr)
        if span[0] is None:
            continue
        out.append({
            "address": raw_addr,
            "range": span,
            "manifest_id": row.get("id", ""),
            "photo": row.get("primary_image") or row.get("primary_file") or row.get("facade_image_file") or row.get("local_images") or "",
            "url": row.get("primary_source_page") or row.get("source_page") or row.get("source_page_url") or "",
            "photo_date_raw": row.get("photo_date") or row.get("photo_capture_date") or "",
            "published_raw": row.get("source_publish_date") or "",
            "rights": row.get("rights") or row.get("license_permission") or row.get("copyright_reuse") or row.get("reuse_rights") or "",
            "qa": row.get("qa_status") or row.get("match_status") or "",
            "hash": row.get("sha256") or "",
        })
    return out


def conditional_value(obj: dict, key: str) -> str:
    return str(obj.get(key) or "")


def main() -> None:
    for required in (SRC_GIS, SRC_ATLAS, UE_SNAPSHOT, COUNTY_EVIDENCE, COUNTY_SCOPE):
        if not required.is_file():
            raise FileNotFoundError(f"Required read-only source missing: {required}")
    city = csv_rows(SRC_GIS)
    county = csv_rows(COUNTY_EVIDENCE)
    scope = {r["county_id"]: r for r in csv_rows(COUNTY_SCOPE)}
    by_county = {r["county_id"]: r for r in county}
    atlas = json.loads(SRC_ATLAS.read_text(encoding="utf-8"))
    facets = atlas["facades"]
    snapshot = json.loads(UE_SNAPSHOT.read_text(encoding="utf-8"))
    status = json.loads(SOURCE_REVIEW.read_text(encoding="utf-8"))
    assert len(city) == 134, f"City footprint inventory changed: {len(city)}"
    assert snapshot.get("actor_count") == len(snapshot["actors"]), "Snapshot count mismatch"
    collectors = {key: collect_alias_records(path) for key, path in COLLECTORS.items()}

    # City geographic coordinates are WGS84. The local affine reference is a
    # 1525->2022 County footprint centroid; used for triage ONLY, not for survey.
    lat0, lon0, e0, n0 = 41.9101204, -87.6354469, 1174210.35, 1910609.70
    lat_ft, lon_ft = 364000.0, 273000.0
    county_points = [(r["county_id"], float(r["centroid_east_ft"]), float(r["centroid_north_ft"])) for r in county]
    county_actor_map = collections.defaultdict(list)
    for actor in snapshot["actors"]:
        match = re.fullmatch(r"(P17Z|SB|ND|NDF|P17T)_(\d+)", actor.get("label") or "")
        if match:
            county_actor_map[match.group(2)].append(actor)

    source_cache: dict[str, tuple[str, str]] = {}
    gid_to_map: dict[str, str] = {}
    output = []
    actor_links = []
    atlas_matched: collections.Counter[str] = collections.Counter()
    cityid_to_code: dict[str, str] = {}

    for rec in city:
        street = rec["street"].replace(" St", "")
        block = rec["block"]
        side = rec["side_of_street"].lower()
        city_id = rec["building_footprint_id"]
        area = float(rec["approx_footprint_area_m2"])
        center_lat = float(rec["footprint_centroid_lat"])
        center_lon = float(rec["footprint_centroid_lon"])
        e = e0 + (center_lon - lon0) * lon_ft
        n = n0 + (center_lat - lat0) * lat_ft
        near = sorted(((math.hypot(x-e,y-n), cid) for cid,x,y in county_points))
        near_dist, near_id = near[0]
        next_dist = near[1][0]
        if city_id in KNOWN_MATCH:
            chosen_id = KNOWN_MATCH[city_id]
            record = by_county[chosen_id]
            chosen_dist = math.hypot(float(record["centroid_east_ft"])-e, float(record["centroid_north_ft"])-n)
            match_rule = "CONFIRMED_SOURCE_SURVEY_AND_RECEIPTS"
        elif near_dist <= 14.0 and next_dist - near_dist >= 6.0:
            chosen_id, chosen_dist, match_rule = near_id, near_dist, "CENTROID_CANDIDATE_ONLY_2022_VS_2025"
        else:
            chosen_id, chosen_dist, match_rule = "", near_dist, "COUNTY_MATCH_UNRESOLVED"
        addr_range = (int(rec["primary_from"]), int(rec["primary_to"]))
        site = city_id in SITE_PIN
        exclusion = site or (street == "N Wieland" and rec["street_address_label"] == "1524-1530 N Wieland St")
        region_id = region(street, block)
        code = ("HIST-" if site else "PHY-") + street_tag(street) + ("S" if block.startswith("1400") else "N") + "-" + side_tag(side) + "-" + city_id
        gid_to_map[city_id] = chosen_id
        cityid_to_code[city_id] = code

        # Atlas pages are sparse, and no address-only match proves actual
        # photograph/footprint identity; keep all merges explicitly candidate.
        pages = []
        photo_rels = []
        photo_hashes = []
        urls = []
        capture_dates = []
        publication_dates = []
        image_statuses = []
        rights_statuses = []
        for item in facets:
            if street not in item.get("street", ""):
                continue
            if not overlaps(addr_range, spans(item.get("address_internal", ""))):
                continue
            # Keep known 1529 Wieland out: the atlas source includes no such page.
            pages.append(item["id"])
            atlas_matched[item["id"]] += 1
            media = item.get("primary") or {}
            if media.get("file"):
                rel = media["file"]
            else:
                # A historical candidate may have a local file but cannot prove
                # the building is still present.
                rel = next((a.get("file") for a in item.get("candidates", []) if a.get("file")), "")
            if rel:
                photo_rels.append(rel)
                if rel not in source_cache:
                    source_cache[rel] = hash_existing_photo(rel)
                sha, photo_state = source_cache[rel]
                if sha:
                    photo_hashes.append(sha)
            if media.get("source_page_url"):
                urls.append(media["source_page_url"])
            if media.get("photo_capture_date"):
                capture_dates.append(str(media["photo_capture_date"]))
            if media.get("source_publication_date"):
                publication_dates.append(str(media["source_publication_date"]))
            if media.get("photo_status"):
                image_statuses.append(media["photo_status"])
            if media.get("rights", {}).get("status"):
                rights_statuses.append(media["rights"]["status"])

        manifest = []
        for item in collectors.get(street + ":" + ("1400" if block.startswith("1400") else "1500"), []):
            if overlaps(addr_range, item["range"]):
                manifest.append(item)
        collector_ids = [item["manifest_id"] for item in manifest if item["manifest_id"]]
        source_urls = list(dict.fromkeys(urls + [item["url"] for item in manifest if item["url"]]))
        collector_images = [item["photo"] for item in manifest if item["photo"]]
        collector_hashes = [item["hash"] for item in manifest if item["hash"]]
        collector_dates = [item["photo_date_raw"] for item in manifest if item["photo_date_raw"]]
        source_date_note = "; ".join(dict.fromkeys(collector_dates))

        screen = rec["spatial_candidate_screen"]
        frontage = rec["frontage_review"]
        address = rec["street_address_label"]
        cluster = ""
        if street == "N Wieland" and rec["primary_from"] == "1401":
            cluster = "25 City 2025 polygons share 1401 N Wieland; independent frontage segmentation REQUIRED"
        elif street == "N Wells" and rec["primary_from"] == "1440":
            cluster = "14 City 2025 polygons share 1440 N Wells; distinguish frontage from interior buildings"
        elif "-" in address and addr_range[0] != addr_range[1]:
            cluster = "Address range on one City polygon; verify one continuous architectural facade"
        elif "rear" in screen.lower() or "interior" in frontage.lower():
            cluster = "Rear or interior footprint; no principal street-front claim"
        elif exclusion:
            cluster = "Project-lot historic or 1529 image-crop conflict"
        if site:
            condition = "DEMOLITION_ACTIVITY_PERMITTED_PHYSICAL_OUTCOME_UNKNOWN"
            condition_detail = "2026 permit; 2022 shell retained hidden in UE as historical excluded form"
            cond_confidence = "HIGH hold; physical outcome UNVERIFIED"
        else:
            condition, condition_detail, cond_confidence = HOLD_OVERRIDES.get(
                (street, address), ("FIELD_CONDITION_UNVERIFIED", f"City geometry updated {CITY_DATA_DATE}; no dated 2026-11-15 field proof", "LOW")
            )
            if street == "N Wells" and 1520 <= addr_range[0] <= 1532 and side == "west":
                condition, condition_detail, cond_confidence = (
                    "REDEVELOPMENT_DEMOLITION_OUTCOME_UNKNOWN",
                    "2026-05-01 permit B101080797 at 1520; 2026-10-28 inspections show processing, not removal",
                    "HIGH hold; physical outcome UNVERIFIED"
                )
            if street == "N Wieland" and 1546 <= addr_range[0] <= 1548:
                condition, condition_detail = (
                    "BUILT_CONSTRUCTION_STATUS_UNVERIFIED",
                    "Atlas Wieland north collector explicitly requires field verification at 1547",
                )
        if site:
            # City 2025 addresses are the two historic parcel structures, NOT
            # documentary proof of the 2026 new building's final geometry.
            currentness = "HISTORICAL_EXCLUDED_UNREAL"
        elif rec["existing_facade_verified"] == "YES":
            currentness = "SOURCE_ALREADY_VERIFIED"
        else:
            currentness = "UNVERIFIED"
        pin = SITE_PIN.get(city_id, "")

        actors = county_actor_map.get(chosen_id, []) if chosen_id else []
        visible_actor_labels = []
        all_actor_labels = []
        ue_assets = []
        for act in actors:
            components = act.get("components") or []
            all_actor_labels.append(act.get("label", ""))
            visible = any(bool(c.get("visible")) for c in components)
            if visible:
                visible_actor_labels.append(act.get("label", ""))
            for comp in components:
                if comp.get("mesh"):
                    ue_assets.append(comp["mesh"])
                actor_links.append({
                    "physical_building_id": code,
                    "address": address,
                    "county_2022_objectid": chosen_id,
                    "link_method": match_rule,
                    "snapshot_utc": snapshot["utc"],
                    "actor_label": act.get("label", ""),
                    "ue_actor_path": act.get("path", ""),
                    "ue_mesh_path": comp.get("mesh", ""),
                    "ue_material_paths": "|".join(comp.get("materials") or []),
                    "component_visible": str(bool(comp.get("visible"))).upper(),
                    "editor_hidden": str(bool(act.get("editor_hidden"))).upper(),
                    "asset_scope": "COUNTY_OBJECT_PER_ACTOR",
                })

        if city_id in ("306143", "815229"):
            tile = "xm04" if city_id == "306143" else "xm05"
            extra = []
            for act in snapshot["actors"]:
                label = act.get("label", "")
                if (label.startswith("R15_PART_") and tile in label and "yp01" in label) or (
                    city_id == "306143" and label == "Neighbour1525_RoofFeatures"
                ):
                    extra.append(act)
                    all_actor_labels.append(label)
                    if any(bool(c.get("visible")) for c in act.get("components", [])):
                        visible_actor_labels.append(label)
                    for comp in act.get("components", []):
                        if comp.get("mesh"):
                            ue_assets.append(comp["mesh"])
                        actor_links.append({
                            "physical_building_id": code,
                            "address": address,
                            "county_2022_objectid": chosen_id,
                            "link_method": "DIRECT_R15_NEIGHBOR_SLOTS_AND_SNAPSHOT",
                            "snapshot_utc": snapshot["utc"],
                            "actor_label": label,
                            "ue_actor_path": act.get("path", ""),
                            "ue_mesh_path": comp.get("mesh", ""),
                            "ue_material_paths": "|".join(comp.get("materials") or []),
                            "component_visible": str(bool(comp.get("visible"))).upper(),
                            "editor_hidden": str(bool(act.get("editor_hidden"))).upper(),
                            "asset_scope": "MIXED_GRID_PART_CONTAINS_NEIGHBOR; DO_NOT_ASSIGN_ENTIRE_MESH_TO_ONLY_THIS_FOOTPRINT",
                        })

        confidence = ("HIGH - surveyed identity and source" if city_id in KNOWN_MATCH else
                      "LOW - unresolved city-to-county identity" if not chosen_id else
                      "MEDIUM - centroid proximity only, not parcel")
        publication = ";".join(dict.fromkeys(publication_dates))
        capture = ";".join(dict.fromkeys(capture_dates))
        output.append({
            "physical_building_id": code,
            "physical_id_scope": "HISTORIC_PROJECT_SITE_RECORD" if site else "CITY_POLYGON_CANDIDATE__NOT_CERTIFIED_ONE_FACADE",
            "region_owner": region_id,
            "street": street,
            "block": block,
            "street_side": side.upper(),
            "address_label_2025": address,
            "address_from": addr_range[0],
            "address_to": addr_range[1],
            "aliases_or_cluster_note": cluster,
            "gis_inventory_id": rec["inventory_id"],
            "city_2025_bldg_id": city_id,
            "city_2025_centroid_lat": rec["footprint_centroid_lat"],
            "city_2025_centroid_lon": rec["footprint_centroid_lon"],
            "city_2025_bbox_w_s_e_n": "|".join((rec["bbox_west_lon"], rec["bbox_south_lat"], rec["bbox_east_lon"], rec["bbox_north_lat"])),
            "city_2025_approx_footprint_m2": f"{area:.1f}",
            "city_source_date": CITY_DATA_DATE,
            "city_feature_url": rec["source_feature_url"],
            "cook_pin_2025": pin,
            "parcel_match_status": "SURVEY_SITE_PARCEL" if site else "NO_COOK_PARCEL_PIN_JOIN_YET",
            "county_2022_footprint_objectid": chosen_id,
            "county_2022_centroid_east_ft": conditional_value(by_county.get(chosen_id, {}), "centroid_east_ft"),
            "county_2022_centroid_north_ft": conditional_value(by_county.get(chosen_id, {}), "centroid_north_ft"),
            "county_2022_ground_ft": conditional_value(by_county.get(chosen_id, {}), "ground_ft"),
            "county_2022_high_point_ft": conditional_value(by_county.get(chosen_id, {}), "max_point_ft"),
            "county_2022_address": conditional_value(by_county.get(chosen_id, {}), "address"),
            "county_2022_source_date": COUNTY_DATA_DATE,
            "city_county_match": match_rule,
            "city_county_centroid_distance_ft_approx": f"{chosen_dist:.1f}",
            "nearest_county_2022_objectid_unverified": near_id,
            "nearest_county_2022_distance_ft_approx": f"{near_dist:.1f}",
            "next_county_candidate_distance_ft_approx": f"{next_dist:.1f}",
            "identity_confidence": confidence,
            "atlas_facade_ids": "|".join(sorted(set(pages))),
            "collector_ids": "|".join(sorted(set(collector_ids))),
            "atlas_image_relative_paths": "|".join(dict.fromkeys(photo_rels)),
            "atlas_primary_image_sha256": "|".join(dict.fromkeys(photo_hashes)),
            "collector_image_paths": "|".join(dict.fromkeys(collector_images)),
            "collector_supplied_sha256": "|".join(dict.fromkeys(collector_hashes)),
            "photo_capture_date_raw": capture or "UNKNOWN",
            "source_publication_date_raw": publication or "UNKNOWN",
            "collector_photo_date_raw_unverified": source_date_note or "UNKNOWN",
            "image_source_pages": "|".join(dict.fromkeys(source_urls)),
            "atlas_photo_status": "|".join(dict.fromkeys(image_statuses)) or "NO_ATLAS_PAGE",
            "atlas_reuse_rights": "|".join(dict.fromkeys(rights_statuses)) or "UNVERIFIED",
            "photo_frontage_extent": "UNVERIFIED_FULL_ELEVATION" if photo_rels else "NO_PRIMARY_CURRENT_FRONT_PHOTO",
            "condition_asof": AS_OF,
            "condition_status": condition,
            "condition_evidence_dates_note": condition_detail,
            "condition_confidence": cond_confidence,
            "2026_facade_existence": currentness,
            "screen_classification": screen,
            "corner_return": "CORNER_SEGMENT_NEEDS_SURVEY",
            "ue_level_snapshot_utc": snapshot["utc"],
            "ue_county_labels": "|".join(sorted(set(all_actor_labels))),
            "ue_current_visible_labels": "|".join(sorted(set(visible_actor_labels))),
            "ue_mesh_assets": "|".join(sorted(set(ue_assets))),
            "ue_identity_scope": "CONTAINS_SHARED_R15_GRID_SEGMENTS" if city_id in ("306143", "815229") else "ID_MATCH_ONLY" if chosen_id else "NO_IDENTIFIED_SNAPSHOT_ACTOR",
            "qa_hold": ("YES" if not pages or currentness != "SOURCE_ALREADY_VERIFIED" or exclusion else "NO"),
            "required_next_evidence": "Street/parcel polygon and dated full-front photo; distinguish grouped addresses, owner-supplied condition, rights and photo angle",
        })

    county_collisions = collections.Counter(row["county_2022_footprint_objectid"] for row in output if row["county_2022_footprint_objectid"])
    for row in output:
        if row["county_2022_footprint_objectid"] and county_collisions[row["county_2022_footprint_objectid"]] > 1:
            row["identity_confidence"] += "; COUNTY_ID_SHARED_BY_MULTIPLE_CITY_ROWS"
            row["qa_hold"] = "YES"

    output.sort(key=lambda x: (x["street"], x["block"], int(x["address_from"]), x["street_side"], x["gis_inventory_id"]))
    actor_links.sort(key=lambda x: (x["physical_building_id"], x["actor_label"], x["ue_actor_path"]))
    cols = list(output[0])
    write_csv("physical_identity_crosswalk.csv", output, cols)
    write_csv("ue_actor_identity_links.csv", actor_links, list(actor_links[0]))

    unmatched = []
    for page in facets:
        if not atlas_matched[page["id"]]:
            unmatched.append({
                "atlas_id": page["id"], "street": page.get("street", ""),
                "address_internal": page.get("address_internal", ""),
                "source_photo_reference": (page.get("primary") or {}).get("file") or "",
                "hold": "No unambiguous City 2025 GIS candidate for current address/range; inspect street and current footprint first",
            })
    write_csv("atlas_pages_unjoined.csv", unmatched, ["atlas_id", "street", "address_internal", "source_photo_reference", "hold"])

    cases = []
    for case_id, street, from_no, to_no, side, label, dates, rule, evidence, confidence in CASE_SPECS:
        matched = [
            row for row in output
            if row["street"] == street
            and row["street_side"] == side
            and overlaps((from_no, to_no), (int(row["address_from"]), int(row["address_to"])))
        ]
        atlas_ids = [page["id"] for page in facets
                     if page.get("street") == street
                     and overlaps((from_no, to_no), spans(page.get("address_internal", "")))]
        cases.append({
            "hold_id": case_id,
            "region_owner": (
                "WIELAND_SOUTH|WIELAND_NORTH" if from_no < 1500 <= to_no
                else region(street, "1400" if to_no < 1500 else "1500")
            ),
            "street": street,
            "address_range": label,
            "address_from": from_no, "address_to": to_no,
            "side": side,
            "physical_ids": "|".join(dict.fromkeys(row["physical_building_id"] for row in matched)),
            "city_2025_footprint_ids": "|".join(dict.fromkeys(row["city_2025_bldg_id"] for row in matched)),
            "county_2022_footprint_ids_corroborated_or_tentative": "|".join(
                dict.fromkeys(row["county_2022_footprint_objectid"] for row in matched if row["county_2022_footprint_objectid"])
            ),
            "atlas_ids": "|".join(sorted(set(atlas_ids))),
            "observed_or_admin_dates": dates,
            "finding_and_hard_gate": rule,
            "evidence_path_under_atlas_or_repo": evidence,
            "confidence": confidence,
            "permission": "Private research only; no third-party image redistribution",
        })
    write_csv("current_condition_holds.csv", cases, list(cases[0]))

    # Structural intersection slots to keep corner returns from being silently
    # double-counted or lost when the mailing address is on a cross street.
    corner = []
    for main_street in ("N Wieland", "N Wells"):
        for cross, cross_num in (("W Schiller", 1400), ("W Burton", 1500), ("W North Avenue", 1600)):
            for edge in ("east", "west"):
                for direction in ("south of cross", "north of cross"):
                    inside = (cross_num != 1400 or direction == "north of cross") and (
                        cross_num != 1600 or direction == "south of cross")
                    corner.append({
                        "corner_slot_id": f"COR-{street_tag(main_street)}-{cross_num}-{edge[0].upper()}-{direction[0].upper()}",
                        "main_street": main_street,
                        "cross_street": cross,
                        "intersection_address": cross_num,
                        "frontage_side": edge,
                        "building_on": direction,
                        "atlas_study_status": "INSIDE_2_BLOCK_CORRIDOR" if inside else "OUTSIDE_BOUNDARY_CONTEXT",
                        "city_2025_primary_address_join": "UNRESOLVED_CROSS_STREET_MAILING_ADDRESS",
                        "rule": "Confirm street-facing return in original footprint and dated photo; do not count separate building from alternate corner address",
                    })
    write_csv("corner_return_slots.csv", corner, list(corner[0]))

    # Preserve the *entire* actor/component identity and materials of the
    # immediate neighbors plus the two excluded project-lot historical forms.
    neighborhood_ids = {"780226", "781632", "781075", "781331"}
    immediate = []
    for actor in snapshot["actors"]:
        label = actor.get("label", "")
        filt = re.fullmatch(r"(P17Z|SB|ND|NDF|P17T)_(\d+)", label)
        is_relevant = bool(filt and filt.group(2) in neighborhood_ids)
        is_relevant |= label in (
            "R15_PART_opaque_xm04_yp01_part01", "R15_PART_glass_xm04_yp01_part01",
            "R15_PART_opaque_xm05_yp01_part01", "R15_PART_glass_xm05_yp01_part01",
            "Neighbour1525_RoofFeatures",
        )
        if is_relevant:
            immediate.append({
                "label": label, "actor_path": actor.get("path"), "location_cm": actor.get("loc"),
                "editor_hidden": actor.get("editor_hidden"), "components": actor.get("components"),
                "physical_ids": ["PHY-WN-E-306143"] if "781632" in label or "1525" in label or "_xm04_yp01" in label else
                                ["PHY-WN-E-815229"] if "780226" in label or "1533" in label or "_xm05_yp01" in label else
                                ["HIST-WN-E-305926"] if "781331" in label else ["HIST-WN-E-815230"] if "781075" in label else [],
                "warning": "R15 actor is a multi-building grid part; isolate only source-documented material faces",
            })
    (HERE / "ue_immediate_neighbors.json").write_text(
        json.dumps({"snapshot_utc": snapshot["utc"], "snapshot_level": snapshot["level"],
                    "actor_count": snapshot["actor_count"], "errors": snapshot["errors"],
                    "neighbor_actors": immediate}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8")
    assert len(immediate) >= 11, f"Immediate-neighbor snapshot actors missing: {len(immediate)}"

    # The designed 1529 building is a separate UE design asset. A City 2025
    # historical footprint entry does not automatically name its geometry.
    (HERE / "subject_project_site.json").write_text(json.dumps({
        "stable_project_identity": "PROJECT-1529-N-WIELAND",
        "designed_site": "1527-1531 North Wieland Street, Chicago, Illinois",
        "per_photo_atlas": "EXCLUDE_1529_WIELAND_FACADE_PHOTOGRAPH",
        "per_unreal": "PRESERVE_DESIGNED_PROJECT_BUILDING",
        "two_2025_cook_parcel_pins": [
            {"pin": "17-04-203-011-0000", "address_alias": "1527 N Wieland",
             "historic_city_footprint_id": "305926", "historic_county_2022_objectid": "781331",
             "current_field_condition": "DEMOLITION_PERMIT_NO_FINAL_FIELD_PROOF"},
            {"pin": "17-04-203-010-0000", "address_alias": "1529 / 1531 N Wieland",
             "historic_city_footprint_id": "815230", "historic_county_2022_objectid": "781075",
             "current_field_condition": "DEMOLITION_PERMIT_NO_FINAL_FIELD_PROOF"},
        ],
        "record_survey_2025_08_20": {
            "frontage_ft": 49.50, "depth_ft": 102.20,
            "note": "Record site rectangle governs, including rear-depth adjustment from county parcels",
        },
        "unreal_snapshot_level": snapshot["level"],
        "unreal_snapshot_utc": snapshot["utc"],
        "new_design_actor_mapping": "USE_SAVED_PROJECT_SOURCE_RECEIPTS; never relabel historic neighbor as 1529",
        "sources": ["PLAN.md", "phase2_results.md", "review/phase20/nearby_detail/scope_exclusions.json"],
    }, indent=2) + "\n", encoding="utf-8")

    receipt = {
        "as_of": AS_OF,
        "gis_count": len(city),
        "region_counts": dict(collections.Counter(x["region_owner"] for x in output)),
        "footprint_2025_unique_ids": len(set(x["city_2025_bldg_id"] for x in output)),
        "county_match_status_counts": dict(collections.Counter(x["city_county_match"] for x in output)),
        "atlas_page_count": len(facets),
        "atlas_page_joined_count": len(facets) - len(unmatched),
        "atlas_pages_without_city_join": [x["atlas_id"] for x in unmatched],
        "atlas_pages_joined_to_multiple_polygons": dict((k, v) for k, v in atlas_matched.items() if v > 1),
        "city_county_collisions": dict((k, v) for k, v in county_collisions.items() if v > 1),
        "condition_holds": len(cases),
        "corner_slots": len(corner),
        "photo_hashes_generated_from_read_only_files": len([k for k,v in source_cache.items() if v[0]]),
        "ue_actor_snapshot": {
            "path": str(UE_SNAPSHOT), "utc": snapshot["utc"], "level": snapshot["level"],
            "actor_count": snapshot["actor_count"], "errors": snapshot["errors"],
            "dirty_maps": snapshot["dirty_maps"], "dirty_content": snapshot["dirty_content"],
        },
        "ue_receipt_façade_target_count": status.get("facade", {}).get("targets"),
        "ue_snapshot_sha256": hashlib.sha256(UE_SNAPSHOT.read_bytes()).hexdigest(),
        "ue_snapshot_read_method": "OFFLINE JSON PARSE ONLY",
        "source_copyright": "Uncleared; no images copied, edited, downloaded, or embedded.",
        "limitations": [
            "City 2025 IDs are footprint candidate IDs, not certified physical street-facade IDs.",
            "Nonproject Cook County PIN parcel mapping is unavailable. County OBJECTIDs are not PINs.",
            "City and County crosswalk for nonproject entries uses approximate centroid triage only.",
            "No current-condition field presence established by issuance or progress of demolition permits.",
            "No corner-return buildings whose primary mailing address is a cross street were added.",
            "R15 grid actors may include other objects; actor visibility is not building-specific.",
        ],
    }
    (HERE / "crosswalk_receipt.json").write_text(
        json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({
        "city_records": len(city), "zone_counts": receipt["region_counts"],
        "county_crosswalk": receipt["county_match_status_counts"],
        "source_pages": len(facets), "unmatched_atlas": unmatched,
        "immediate_snapshot_actors": len(immediate),
        "crosswalk_rows": len(output), "actor_link_rows": len(actor_links),
        "condition_case_rows": len(cases), "corner_return_slots": len(corner),
        "duplicated_county_match_ids": len(receipt["city_county_collisions"]),
    }, indent=2))


if __name__ == "__main__":
    main()
