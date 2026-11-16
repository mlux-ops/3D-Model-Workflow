"""Curated architectural evidence schedule joined to the read-only UE receipts.

Keep photographs as referenced source URLs; never embed or copy source photos.
"""

from __future__ import annotations

import csv
from pathlib import Path


HERE = Path(__file__).resolve().parent


CURATION = {
    "790225": ("1400-Schiller-corner", "2025-03 source brochure", "unknown", "Two-storey commercial corner; faceted/curved bay, decorated parapet and long Schiller return; colorful mural in brochure", "Retain measured shell and two public faces. Fit corner bay and parapet to existing XY/height; use licensed neutral color map; do not reproduce mural", "HOLD_2026_CURRENTNESS_AND_MURAL_RIGHTS", "2025 Canvas flyer, NW corner N Wells/W Schiller; brochure photo is oblique toward Schiller", "https://canvasrealestate.com/wp-content/uploads/2025/03/1400-N.-Wells-Street_CANVAS_Flyer-2.pdf"),
    "790093": ("1401-east", "2025-06-12 City footprint", "none", "City metadata: 3 storeys, built 1915; no verified visible facade", "Retain survey-derived shell; defer named material, storefront dimensions, ornamental roof and bay layout to imagery", "HOLD_PHOTO_AND_CORNER_RETURN", "City footprint 815317; no usable photo", "https://data.cityofchicago.org/resource/syp8-uezg.json?bldg_id=815317"),
    "789798": ("1403-east", "2025-06-12 City footprint", "none", "City metadata: 4 storeys, built 1903; no verified visible facade", "Retain measured XY and roof; treat NDF red brick/window grid as owner-approved visual inference, not as-built", "HOLD_PHOTO", "City footprint 815316", "https://data.cityofchicago.org/resource/syp8-uezg.json?bldg_id=815316"),
    "789406": ("1407-east", "2025-06-12 City footprint", "none", "City metadata: 4 storeys; 1405 storefront lead has no City-address match", "Retain base shell, split bays only on physical breaks confirmed by separate evidence; material remains inferred", "HOLD_PHOTO_AND_1405_ALIAS", "City footprint 815315; atlas merchant-directory lead 1405", "https://data.cityofchicago.org/resource/syp8-uezg.json?bldg_id=815315"),
    "789102": ("1411-rear", "2025-06-12 City footprint", "none", "City bldg 311241 explicitly says REAR BLDG; county band 1, not proven street-facing", "Preserve in surrounding scene if existing; no N Wells principal facade detailing or street-facing count", "HOLD_REAR_NO_PUBLIC_FRONTAGE", "City footprint 311241; match to county rear is provisional", "https://data.cityofchicago.org/resource/syp8-uezg.json?bldg_id=311241"),
    "789133": ("1411-principal", "2025-06-12 City footprint", "none", "City bldg 815314: 4 storeys; no verified current frontage image", "Retain source envelope and provisional neutral window grid, but do not count a separate 1405/1409/1411 unit absent identity map", "HOLD_PHOTO", "City footprint 815314; may share mailing range", "https://data.cityofchicago.org/resource/syp8-uezg.json?bldg_id=815314"),
    "787860": ("1414-south-or-north-section-A", "undated Redfin listing image; City 2025-06-12", "unknown", "Photo depicts red brick six-storey residential frontage, balconies, dark window frames, central 1414 canopy and pale base; precise actor section unknown", "Keep measured segmentation and balcony depth from native mesh; use brick, pale plinth and dark rails where image matches this actual section", "HOLD_SECTION_IDENTITY_AND_IMAGE_DATE", "Source 1414 photo sha256 aa33b4fe...; may share one physical envelope with county 790018", "https://www.redfin.com/IL/Chicago/1414-N-Wells-St-60610/unit-506/home/14116559"),
    "790018": ("1414-south-or-north-section-B", "undated Redfin listing image; City 2025-06-12", "unknown", "Same 1414 photo shows predominant red-brick upper walls and pale ground plinth, but this actor currently has inferred limestone main wall", "Reconcile 787860 and 790018 against same building photograph and footprint; repair main limestone mismatch only after section matching", "HOLD_SECTION_IDENTITY_AND_MATERIAL_MISMATCH", "City one footprint 310423; county has two active building actors; source photo sha256 aa33b4fe...", "https://www.redfin.com/IL/Chicago/1414-N-Wells-St-60610/unit-506/home/14116559"),
    "788144": ("1419-1421-section-A", "2023-06 marketing brochure; City 2025-06-12", "unknown", "Brochure photo: low red-brick commercial frontage, stone horizontal bands, broad arched glazed openings, recessed shopfronts and pass-through; many tenants", "Assign front arches to measured continuous street wall only after checking whether two county features are parts of one building", "HOLD_2026_DATE_AND_TWO_COUNTY_FEATURES", "2023 Canvas brochure original photo; City footprint 310597; leased storefront outline is not physical building border", "https://canvasrealestate.com/wp-content/uploads/2023/06/1419-N.-Wells-Street_CANVAS_Flyer.pdf"),
    "788599": ("1419-1421-section-B", "2023-06 marketing brochure; City 2025-06-12", "unknown", "Same red-brick arched low-rise retail evidence; rear or secondary volume may be taller than front and has not been matched", "Keep measured roof and existing actor pending segmentation; do not extrapolate retail arches onto unseen rear/higher volume", "HOLD_2026_DATE_AND_SECTION_IDENTITY", "City one 1419-1421 footprint; two county features 788144 and 788599; patio/tenant mapping not geometry count", "https://canvasrealestate.com/wp-content/uploads/2023/06/1419-N.-Wells-Street_CANVAS_Flyer.pdf"),
    "787027": ("1429-1431-east", "2025-06-12 City footprint", "none", "City storey count 0/missing; county LiDAR max-point 98+ ft above ground may include obstructions", "Keep measured mass with neutral color; no asserted floors, parapet or storefront until photograph and roof surface QC", "HOLD_MASS_HEIGHT_AND_PHOTO", "City footprint 815307; county rooftop is not verified by max_point_ft", "https://data.cityofchicago.org/resource/syp8-uezg.json?bldg_id=815307"),
    "787287": ("1433-east", "2025-06-12 City footprint", "none", "City metadata 7 storeys/built 1901; county point-range roughly 56 ft; mutually incompatible without source inspection", "Hold vertical window grid and roof-height inference; measure native mesh and recheck separate building footprint at 1435/1437", "HOLD_STORIES_VS_HEIGHT_CONFLICT", "City footprint 815308; nearby 1435 and 1437-1439 have no exact county address matches", "https://data.cityofchicago.org/resource/syp8-uezg.json?bldg_id=815308"),
    "786504": ("1440-Schiller-Place-complex", "2025-06-12 City footprints; 2026-09 county-derived listings", "none", "14 small City unit footprints all 1440, mostly rear/interior; gated circa-1994 Schiller Place rowhouses, not 14 demonstrated N Wells facades", "Retain county envelope as provisional context; isolate only actual street-facing gate/edge after mapped frontage check; do not generate 14 coincident facades", "HOLD_COMPLEX_PHYSICAL_IDENTITY", "City units A-N; source listings describe 3-storey attached townhouses; county actor covers broad alias only", "https://www.redfin.com/IL/Chicago/1440-N-Wells-St-60610/unit-H/home/14116710"),
    "786360": ("1443-east", "2025-06-12 City footprint", "none", "City metadata 2 storeys/built 1891; county max point nearly 86 ft above ground, possible canopy or other source mismatch", "Use measured base/roof mesh only after silhouette check; no forced floor count from max point", "HOLD_STORIES_VS_SURFACE_CONFLICT", "City footprint 309532; no current photograph", "https://data.cityofchicago.org/resource/syp8-uezg.json?bldg_id=309532"),
    "786205": ("1444-west", "2025-06-12 City footprint", "none", "City metadata 3 storeys/built 1879; no verified cladding or openings", "Retain owner-approved inferred dark-brick treatment as clearly inferred; check physical joint with 1440 and 1446", "HOLD_PHOTO", "City footprint 815304", "https://data.cityofchicago.org/resource/syp8-uezg.json?bldg_id=815304"),
    "786134": ("1445-east", "2025-06-12 City footprint", "none", "City storeys 0/missing, built 2007; county 3-storey count and unusually high max point conflict with city metadata", "Preserve roof and XY, verify actual photo or source storeys before modifying visible floor modules", "HOLD_MASS_AND_PHOTO", "City footprint 877982", "https://data.cityofchicago.org/resource/syp8-uezg.json?bldg_id=877982"),
    "785932": ("1446-fire-repair-west", "2024-01-30 fire; 2024-02-08 permit; 2026-03 license", "none post-fire", "Late-19th-century four-storey masonry storefront with upper bay seen in pre-fire imagery; fourth floor burned Jan 2024; permit 101040807 repairs all masonry, lintels and glass block; closure reported, appearance unknown", "Hold source-derived cosmetic changes; preserve present scene shell with post-fire uncertainty; obtain dated post-repair whole elevation before brick/bay/cornice restoration or removal", "HOLD_POST_FIRE_AS_BUILT", "Preservation Chicago, CBS, permit; current NDF main-wall limestone material conflicts with historical brick portrayal", "https://www.preservationchicago.org/threatened-fire-severely-damages-1446-n-wells-in-old-town/"),
    "785856": ("1447-east", "2025-06-12 City footprint", "none", "City metadata 3 storeys; no whole-height front", "Retain reversible neutral material and measured envelope; precise bay/window/entry layout deferred", "HOLD_PHOTO", "City footprint 309192", "https://data.cityofchicago.org/resource/syp8-uezg.json?bldg_id=309192"),
    "785641": ("1448-Fireplace-Inn-west", "2019-11 renovation; 2020-01 report; undated 1500 seed image", "unknown", "Restaurant facade updated 2019; 1500 seed photo left frame shows 1448 Fireplace Inn, but only partial upper context. Operator continues listing 1448", "Maintain independent 1448 actor and restaurant-facing built glazing/roof where independently matched; do not copy old 2019 branding as current", "HOLD_CONTEMPORARY_ELEVATION_AND_ADJOINING_SPLIT", "2019 work covered two buildings; architect IPSA/GC Summit; 2020 REJournals source; undated 1500 source photo captures only part", "https://rejournals.com/summit-completes-remodel-of-old-town-mainstay-the-fireplace-inn/"),
    "785307": ("1450-west", "2025-06-12 City footprint; 2020 report on 1448 tenant", "none", "City metadata one storey; Fireplace Inn occupied two adjoining buildings in 2019, but exact party-wall/tenant limit at 1450 not proven", "Keep 1450 independent measured mesh with visible joint; test if part of 1448 tenant property after parcel/source overlay", "HOLD_BUILDING_TENANT_CROSSWALK", "City footprint 815296, adjacent 1448 bldg 815297; address-independent physical identity required", "https://rejournals.com/summit-completes-remodel-of-old-town-mainstay-the-fireplace-inn/"),
}


def main() -> None:
    with (HERE / "ue_existing_actor_receipts.csv").open("r", encoding="utf-8-sig", newline="") as f:
        receipts = list(csv.DictReader(f))
    if set(CURATION) != {r["county_id"] for r in receipts}:
        raise ValueError("Curated county ID list does not match actual actor receipts")
    records = []
    for receipt in sorted(receipts, key=lambda x: (int(x["source_address"][:4]), x["county_id"])):
        key = receipt["county_id"]
        tag, published, capture, observation, proposal, disposition, provenance, source_url = CURATION[key]
        records.append({
            "candidate_id": receipt["candidate_id"],
            "stable_physical_building_id": "PENDING_IDENTITY_WORKER",
            "county_id": key,
            "city_footprint_id_candidates": receipt["city_footprint_candidate_ids"],
            "address": receipt["source_address"],
            "street_side": receipt["side"],
            "project_zone": "WELLS_SOUTH_1400",
            "architecture_tag": tag,
            "source_provenance": provenance,
            "source_url": source_url,
            "source_publication_or_record_date": published,
            "actual_photo_capture_date": capture,
            "photo_republication_rights": "NOT CLEARED - facts only, no media export",
            "visible_photo_or_documented_observation": observation,
            "numeric_geometry_basis": "county 2022 ISGS surface/Cook footprint; City June 2025 footprint; existing UE mesh; survey certification absent",
            "proposed_offline_geometry_recipe": proposal,
            "inference_authorization": "owner approved inferred surrounding building appearance 2026-11-15; all inferred details labeled",
            "ue_existing_actor": receipt["ue_actor_label"],
            "ue_existing_mesh": receipt["ue_mesh_asset"],
            "qa_disposition": disposition,
            "implementation_owner": "PRIME_UNREAL_ONLY_AFTER_IDENTITY_QA",
        })
    with (HERE / "architecture_schedule.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    print(f"wrote {len(records)} architecture_schedule rows with source URLs and QA")


if __name__ == "__main__":
    main()
