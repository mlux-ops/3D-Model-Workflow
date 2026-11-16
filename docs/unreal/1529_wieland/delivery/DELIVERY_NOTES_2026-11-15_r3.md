# 1529 N. Wieland Street — Unreal Engine 5.9, delivery revision r3

This revision follows the 2026-11-14 r2 delivery and incorporates the owner's four-block surroundings refinement, the newer 2026 façade atlas, and the 27-landmark skyline. The photographic atlas was used for private architectural reference only; its source photographs and third-party screenshots are excluded from this distribution.

## Actual building geometry

- **1438 N Wieland:** A copied six-material façade mesh adds three red-brick window axes, stone courses, balcony rails, and street-level detailing.
- **1446 N Wieland:** A copied façade adds pale limestone/plaster, a three-axis window arrangement, raised entry and steps, garage, and railing. Existing source geometry and elevations were retained.
- **1448 N Wieland:** Three true semicircular limestone-framed lower openings replace a generic rectangular pattern, with solid stair treads, stone cheek walls, iron guards, entry and garage detailing. Riser and window dimensions are inferred where no field measurements are available.
- **1448 N Wells:** The Fireplace Inn frontage has new storefront glazing, mullions, metal entrance framing, canopy and cornice, retaining the measured existing building shell.
- **1562 N Wells:** A modeled Foxtrot frontage with awnings, masonry, storefront glass and entrance replaces the 1562-specific sections of the earlier fitted R15 mesh. Adjacent R15 buildings remain in their original positions and retain their materials; a duplicate shell was not introduced.
- **1539 N Wells:** A copied fitted R15 mesh retains the neighboring building surfaces and adds 1539-specific greystone cornice, dentil, stone belt and sill relief.

The original static-mesh assets remain available in the Unreal project for reversal. Each new building mesh was imported separately and assigned to an existing actor. Named surroundings sublevels were saved, without modifying Datasmith assets or the protected production map.

The immediate 1525 and 1533–1537 N Wieland neighbors retain their already-modeled roof elevations, porch, guard and arcade geometry. One continuous footprint represents 1533–1537. The owner-approved wider four-block surroundings and all original surroundings options are retained.

## Skyline, ground and presentation

All 27 landmarks from the owner's skyline sightline sheet are represented in the previously accepted round-two model. The John Hancock Center has tapering sides, exterior X-bracing and two masts brought back to laser-scan top elevations. The 2022 lidar determines measurable roof heights; photograph-based wall colors, cornices and window grids supplement, rather than overwrite, this control.

The detailed surroundings include 682 native façade actors and 180 street elements, as established before the six targeted façade substitutions. The terrain is a copied, bare-earth surface with shadow casting intentionally disabled. The pointed land island adjacent to the inferred street paving is retained as uncovered terrain, following the earlier native geometry investigation.

The final still set is **1920 × 1080**, following the owner's explicit choice, and includes twelve street/design views, D1 path traced with 1,024 samples, two 27-landmark roof-deck panoramas, and two grazing-light material views. The owner's **November 15 frame-rate revision** requires seven H.264 MP4 delivery files at **1920 × 1080 and constant 23 fps**, preserving the original camera-path duration and walking speed. Unreal's original 30 fps MP4 masters and renderer receipts are retained locally; finished 23 fps delivery MP4s are produced by verified CFR frame conversion, without re-timing the original owner-supplied path JSONs. The packaged 23 fps sidecars identify both the native source frame count and the delivered frame count.

## Remaining accuracy and condition limitations

The city footprint and county-ID crosswalk distinguishes physically separate properties and historic aliases. The physical demolition condition of historical buildings at 1527 and 1531 N Wieland remains unverified; permit records alone are not proof of removal. 2026 conditions at other construction and redevelopment addresses, including several Wells storefronts, have similar holds. Photograph-derived opening dimensions and finish colors outside surveyed geometry are documented assumptions, not measured construction dimensions.

## Sources and redistribution

- Illinois State Geological Survey, 2022 Illinois Height Modernization Program lidar; Cook County and City of Chicago building footprints and Assessor building data.
- OpenStreetMap contributors (ODbL) for place identification and selected outlines.
- Wikimedia Commons image records, author and license metadata are in the internal research indexes; atlas/source photographs, copyrighted provider images and Google imagery are **not shipped** and are **not material textures**.
- Existing `LICENCES.csv` accompanies this revision. The native color/diffuse maps in project materials remain project assets; no atlas photograph was copied into them.

The prior r2 folder is retained for historical comparison. Its packaged application and older short animation depict earlier surroundings. Supersession is recorded only after this new r3 package, videos and actual cloud upload have been verified.
