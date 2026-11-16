# N Wieland south: architecture and offline Unreal refinement

Evidence cutoff: 2026-11-15 (Chicago). Worker 3 / assigned role 4. Scope: both sides of N Wieland from Schiller Street to Burton Place, strictly the 1400–1499 block. Status: source and geometry crosswalk prepared, **not physically certified and not imported**.

## Primary findings

City of Chicago June 2025 footprint inventory has **37 south-Wieland source polygons**, 26 east and 11 west. **25 polygons are labeled 1401 N Wieland** and extend along much of the east side of the block. These are 25 source footprint records, NOT 25 verified architectural facades. Existing county/UE receipts have only a single 1401 address object (county 786487). Their identity and street exposure must be reconciled individually; never duplicate one invented facade across all 25.

The old atlas collector defined “south” as addresses south of the 1529 project and consequently includes 1500–1527 leads, even though those lie **north of Burton**. This assignment ends at Burton. North-zone identity worker/prime controls 1500, 1525, 1527 and 1533–1537; the old 1527 house image and 1531 status remain unresolved physical-condition holds.

The accompanying south_building_crosswalk_and_recipes.csv preserves every City's footprint ID, actual GIS centroid and bounding coordinates, City footprint area, county candidate ID if supported, recorded import actor and asset identity, imported window count/top elevation, source photo and SHA-256, observed attributes, geometry and material recipes, confidence/hold and explicit physical-ID/PIN nulls. Physical building IDs remain PENDING_ROLE2_IDENTITY, not the provisional WS-SOUTH-CityID row keys.

## Identity and measured geometry basis

Source GIS: downloaded private atlas research/gis/coverage_inventory.csv, derived from City dataset syp8-uezg (updated 2025-06-12). Source model: repository review/phase20/nearby_detail/building_evidence.csv and importfacade_records.jsonl, both read-only. The City building footprint ID, Cook County/model county ID and native Unreal actor are different identifiers; never treat numeric resemblance as identity.

Twelve exact-address anchor pairs (1434–1456 and two north-boundary calibrators, 1500/1503) gave a locally fitted centroid coordinate conversion with **1.88 m RMS residual, 5.00 m maximum residual**. This is a location screening aid, not surveying control. Only matching exact-address pairs are considered potential identities. Other close objects with mismatched addresses remain unjoined. The saved native-import visibility is an import-time observation and is NOT a current actor readback. The native measured_top_cm value is archived model control, not a photo-derived roof measurement.

The City footprint area is a 2025 GIS polygon statistic, not a survey dimension; street-parallax photo ratios cannot change native measured widths, setbacks, floor datums or roof Z.

## South architecture schedule

| Address / City ID -> county/UE candidate | Observed evidence | Offline geometry and QC instruction |
|---|---|---|
| **1401**, City 877937–877960 (25 rows) -> partial county 786487 only | Multiple roughly sequential City polygons share one address; no independently verified frontal photo coverage. | Reconcile frontage segmentation and Cook PIN per polygon; identify street-facing edges and individual actor ownership before modifying. Hold facade-specific ornament/material identity and retain measured mass. |
| **1434–1436**, GIS 309897 -> county 786973 | No verified whole-front photo. City area 330.0 m²; native top 1570.81 cm, procedural windows 48. | Preserve measured envelope; identify whether multi-address building has a continuous facade. Generic decoration is owner-authorized inference only. |
| **1438**, GIS 309734 -> county 786720 | **Address 1438 legible** in original 674×1000 JPEG, SHA starts e1edc9a198. Three upper window tiers, red-brick face, pale stone base/corner and belt bands, dark metal three-axis windows and stacked narrow balconies/guards, garage base and curved parapet. Tree crosses upper facade; capture date unknown. City area 142.3 m²; model top 1579.82 cm, 19 generated windows. | Respect three window axes; separate garage plinth, stone belts and central guards. Fit openings to native floor datums; preserve measured roof/top and restrict unsupported parapet outline behind tree. |
| **1442**, GIS 309579 -> county 786497 | No verified whole front. Area 111.9 m²; model top 1517.84 cm. | Retain measured mass, no speculative openings or recolor. |
| **1444**, GIS 309441 -> county 786247 | No verified whole front. Area 131.7 m²; model top 890.85 cm. | Do not interpolate neighboring tall-building height. Preserve own measured roof. |
| **1445**, GIS 815581 -> county 786257 | East side; no verified front photo. Area 105.1 m², model top 1565.86 cm. | Keep independent of 1401 repetitive footprint address; proximity alone does not permit a shared mesh or 1401 geometry. |
| **1446**, GIS 309295 -> county 786005 | **1446 address legible.** Original 450×300 photo has prominent black side bars. Light smooth stone/plaster-like facade, 3-axis vertical windows, left raised entry/stairs, garage at grade, dark terrace/parapet metal railing. Area 121.2 m²; model top 1543.86 cm, 19 generated windows. | Model 3-axis windows, raised entry/stair/guard and garage on copies, retain actual grade and measured top. Exact material, projection and roof-rail dims unverified due to low source resolution. |
| **1448**, GIS 832921 -> county 785705 | **1448 number legible** in original 1536×1080 photo, SHA starts c4a90dfe81. Center red-brick townhouse with three tall pale stone framed semicircular lower windows above sunken garage, raised recessed right entry, pale stone belt/pier system, upper rectangular windows, brick parapet/attic arch, dark perimeter fence. 1446 and 1452 appear in same image; tree masks crest. Area 138.7 m²; model top 1550.05 cm, 36 generated windows. | Isolate middle 1448 facade; actual arches and stone surrounds, upper punched openings, entry stair and garage. Preserve measured roof top. Do not borrow the neighboring facades or infer hidden crest height from perspective. |
| **1452**, GIS 858642 -> county 785423 | Only partially visible at right of 1448 image, red masonry and projecting small upper guards; no full independently verified front. Area 139.6 m²; model top 1282.89 cm. | Use neighboring composite only as contextual hint, not a facade-wide bay plan. |
| **1454**, GIS 858643 -> county 785141 | 2026 listing image shows brick, garage/raised external stair, but view may show REAR or driveway. Area 150.2 m²; model top 950.01 cm. | **ORIENTATION HOLD:** no street facade geometry from rear candidate. |
| **1456**, GIS 891314 -> county 784881 | Retrieved gallery shows roof deck, rear garage and rear-facing elevation. Area 121.6 m², model top 1757.91 cm. | **REAR-ONLY HOLD:** do not map terrace and rear opening positions onto Wieland front. |
| **1458**, GIS 308344 rear/accessory, 308335 street-proximate; no safe county match | 2021 reports old building demolition permit, then 2022 new 1500 building permit; City 2025 still lists two 1458 polygons. Physical status and parcel ownership uncertain. | **DEMOLITION/BURTON HOLD:** do not replace with former house or an unbuilt proposed elevation, do not delete an actor because permits exist. Verify relation to 1500 with PIN, footprint and photo. |

The broader private atlas photo collector has eight candidate street-facing original views (1438, 1446, 1448, 1500, 1503, 1510, 1512, 1516). **Only 1438/1446/1448 are within this worker's strict Schiller–Burton block.** Their original source-page URLs, direct image URLs, dimensions, SHA-256 and missing capture dates are retained in the source CSV. No image is certified current-November-2026, and no image is cleared for redistribution.

## Cross-boundary 1458 / 1500 investigation

2021 demolition reporting identifies a former **1458 N Wieland** site; 2022 reporting documents a proposed/new construction at **1500**. Newer 2025/2026 real-estate evidence identifies 1500 as a finished Booth Hansen-designed **seven-unit** building built circa 2025, with a unit leased January 2026. The retrieved modern 1500 frontal image is 529×720 pixels, SHA prefix edda525e64; capture date and rights are unknown. Its present visual design shows a contemporary broad dark/glazed facade, three regular glazed upper tiers, light projecting top/parapet and recessed street garage.

**City footprint 308125** is labeled 1500 (north of Burton), whereas City **308335** and **308344** retain 1458 labels (south-side end). Model county **784304** labels 1500. The fitted centroid of City 308335 lies near county 784304, but it has a different address, so the output intentionally refuses an identity join. Verify Cook PIN and built frontage and role-2 physical ownership before interpreting these as one replacement parcel, two distinct buildings or stale City geometry. North worker owns any changes to 1500; our photo architectural hint is a research handoff only.

The old 1458 house and 2020–2022 proposal images are **not defensible 2026 source facades**. The real 1500 photograph and leasing evidence provide stronger evidence of a completed building, while parcel footprint and actual date remain separate questions.

## Other demolition holds near project (north-owned)

1527 N Wieland: demolition permit B101082080 issued **2026-06-02**, notice of intent scheduled **2026-07-06 to 2026-08-06**, with site Demo/NESHAPS inspections 2026-06-16, 07-07 and 07-22; the latter passed 07-24. These prove municipal demolition activity and environmental inspection, **not a final DOB signoff or physical removal**. 1531 N Wieland: permit B101082082 issued **2026-06-23**, no matching 1531 environment-notice/inspection rows in the two searched City feeds. Physical demolition outcome for BOTH is unknown as of 2026-11-15; withhold historical house facades and invented vacant lots. See atlas research/wieland_south/demolition_status_addendum.md. These are north/identity holds, not south edit targets.

## Implementation instructions and acceptance

1. **Identity first:** role 2 must finalize physical building ID, PIN, GIS/physical frontage and current county/UE actor mapping. Do not write to shared scripts before identity resolves. Ask prime for exported actor/asset/material/transform/visibility snapshot; this worker has made **zero live Unreal calls**.
2. **Measured versus inferred:** preserve existing measured footprint, grade, top and side setbacks as dimensional controls. Photograph can justify true arch count, bay rhythm, exterior material family, stair/entry positions and cornice form where visible. Do not use pixels to infer absolute elevations or dimensions. Native source window/door counts are generated, not verified window surveys.
3. **Clean geometry:** create reversible copied actor/meshes with opening recesses, glass and thin frames, railings, limestone courses and real curved arches for 1448. Maintain exact footpath/garage grade junctions, party-wall extents and allowed variants. No photo planes, projections, billboard facades, orphan duplicates or hidden overlapping shells.
4. **Materials:** every cladding variant needs a bound diffuse/color map, correct brick/stone physical scale and no visible repeating/mirrored texture blocks. Inspect both neutral light and grazing light. Original photos are factual visual reference only: **never embed copyright-uncleared images in UE, render textures, r3 or externally shared deliverables**.
5. **Prime QC:** for each accepted facade, export stable ID, address aliases, raw source/image hash, true parcel identity, county ID and actor/material slots, current transforms, exact roof Z, window/door and arch count, porch/garage offset, before/after screen evidence, variant visibility and overlap test. Check street-eye, oblique and roof views and both Schiller/Burton boundaries. Retain inference statements for hidden or unphotographed features. Request a native exported geometry snapshot for an independent offline QC pass.

## Source hash verification and error notes

The collector acquisition register has **17 rows**. Its published images/ folder contains **14 original images**, all 14 SHA-256 **PASS**. Three records are absent: PNG listing map thumbnails for 1438, 1454 and 1510; they are not actual facade photographs. source_image_receipts.csv flags these as FAIL_OR_MISSING, rather than asserting the source register is complete. Verify/explain their omission if all collector media are ever repackaged; they are not architectural blockers for this zone.

An initial read of the assigned worker output folder returned Not found because the folder did not yet exist; creating the new folder through the permitted file patch resolved it. A first batch-read helper failed when one missing directory aborted a grouped operation; subsequent separate/known paths were read successfully. All edits are within this exclusive worker folder. Shared PROJECT_MEMORY.md belongs to prime, who should copy these observed error/cause/resolution entries into the central log. No source atlas, UE project, shared records, git, render or delivery state was changed.

## Deliverables

- ARCHITECTURE_AND_QC_HANDOFF.md — this architectural schedule and QC decisions.
- south_building_crosswalk_and_recipes.csv — 37 GIS footprints with archival native references, materials, photo geometry recipes and holds.
- source_image_receipts.csv — 17 source-acquisition rows with URL, pixel dimensions, rights, exact SHA-256 and existence.
- crosswalk_validation.json — count, fit, hash, uncertain join and currentness validation summary.
- build_south_crosswalk.py — reproducible read-only derivation script for the three machine-readable files.

**Outstanding gates:** role-2 stable IDs/PIN and 1401 parcel segmentation, dated late-2026 street photos of gaps, 1458/1500 Burton-edge physical history, and current native state/visual QC export from prime. No facade has been declared ready for final production merely because the City footprint or old listing photo exists.
