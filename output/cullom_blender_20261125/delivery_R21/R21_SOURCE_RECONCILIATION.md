# BL-R21 Source Reconciliation and Remaining Holds

## Controlling project direction

The latest accessible design basis is the **Phase 1 schematic plans dated November 25, 2026** (A101–A104) and **Phase 1 / Phase 2 strategy v2 dated November 24, 2026**. The former is schematic and explicitly not for permit or construction. The latter is a planning direction, not an issued permit. R21 therefore preserves these source statuses and does not imply a permit-ready model.

## Recovered source files

| Source | Recovered identity | Status |
|---|---|---|
| Phase 1 schematic plans Nov 25 | `Phase1_Nov25.pdf`; SHA-256 `EFEE3A67FC600AEA9551FFB51E2EEC3F3B74EC08BDD60726BE05ED7D20F04642`; 1,054,875 bytes | Five-sheet package locally recovered and visually inspected |
| Revit recovery model Nov 22 | `Revit_Recovery_20261122.rvt`; SHA-256 `471491D987ABDADF3D899441E6D0FEAD1FF24A0B321E09831F117FE3B433A8D9`; 168,833,024 bytes | Locally recovered; native element extraction not completed |
| Phase 1 / Phase 2 strategy v2 Nov 24 | Google Doc ID `1JPCYZFG68JVvdhbm3JblWRjvCWsI7pvj69AgzbtxN9c` | Full text inspected; source-stated dimensions and phase logic used |

The designated investigation directory `F:\Shared drives\SHB Jobs\26-030 2300 Cullom be-ambitious` is not present. The actual project workshared root `F:\Shared drives\SHB Jobs\26-030 2300 Cullom` is accessible. Its inventory includes the November 22 recovery Revit model and November 20 Revit candidates, but their authority remains unassigned in the source register. No newer authoritative native Revit model was identified in the accessible BIM inventory.

## Recovered Phase 1 drawing facts

The Nov 25 schematic set records the Phase 1 main building only, with the garage excluded from that permit. It shows the two-floor house, lower level, roof enclosure / stair and mechanical arrangement. It is the latest reviewed layout source, not permit issue. The Nov 24 strategy further states the Phase 1 house is at or under 2,481 SF above grade, two floors over an excluded lower level, roof stair enclosure only, and no garage in the Phase 1 permit.

## Garage and rear-yard coordination implemented in R21

Section 6 of the Nov 24 strategy v2 provides the source-stated Phase 2A dimensional fit test:

- Required rear yard: 32.06 ft × 24.08 ft.
- Rear-yard open space: 225 SF with a 15 ft diameter circle.
- Option A: one-car garage, 12 ft × 20 ft (240 SF), described as fitting by right if the 3 ft 8 1/2 in Oakley side line is maintained and the 15 ft circle remains in the west-side open area.
- Option B: detached two-car garage, 20 ft × 22 ft (440 SF), described as leaving no room for the 15 ft circle and requiring an administrative adjustment under the cited planning strategy.
- A new Oakley curb cut remains to be confirmed through CDOT; the Oakley-side property line constraint also remains to be confirmed.

R21 adds two dimensionally scaled, separate zoning-fit diagram scenes. Each shows the stated 32.06 ft × 24.08 ft rear-yard rectangle, the applicable garage footprint, a 225 SF 15 ft × 15 ft clear test zone and the 15 ft diameter circle. The Option A diagram shows the circle fitting in the remaining west-side area; the Option B diagram shows the circle intersecting the garage footprint. These diagrams test the strategy's dimensions only. They are not survey-located, do not certify setbacks or zoning compliance, and do not select an owner option.

## Revit authority and extraction status

The Nov 22 recovery `.rvt` was copied byte-for-byte from the accessible workshared folder to `source_recovery`. A temporary read-only Revit 2025 audit add-in was compiled and registered. Revit 2025 launched and registered the add-in, but its process did not reach a successful model-open / export receipt. The application became unresponsive during startup, and the audit JSON was not produced. The file is therefore recovered but not natively inspected; no element-level Revit comparison or claim of Revit authority is made. The Nov 20 candidate files remain inventory-only / authority unassigned. Revit 2025 runtime did not provide a successful native extraction in this pass.

## R21 model scope and preservation

R21 is a successor to R20. It retains the R20 Phase 1 scene, both unselected garage collections, the two mutually exclusive final-property scenes, accepted R19 geometry, roof pavers, covered-roof design intent, materials, cameras, packed images and neighborhood context. New content is limited to the two R21 zoning-fit diagram scenes. The original R18/R19/R20 releases are retained in the release packet.

## Remaining professional coordination holds

1. Obtain the signed Nov 19 plat / survey and spot grades, verify lot orientation, boundaries, curb and exact rear-yard geometry.
2. Confirm the 15 ft circle and 225 SF area placement against the signed survey and architect's zoning interpretation.
3. Confirm Oakley side-yard line, garage setbacks, height, accessory-building coverage and whether Option A's by-right interpretation is accepted.
4. Obtain CDOT curb-cut / driveway approval and resolve access/apron geometry.
5. Obtain owner/architect selection of Option A or Option B.
6. Complete engineer design for CMU reinforcement, foundations, lintels, roof/deck, connections and fire separation.
7. Resolve overhead-door clear opening and track/opener headroom. The preliminary structural review previously identified a headroom conflict.
8. Resolve roof drainage, waterproofing, thresholds and building/garage interfaces.
9. Complete native Revit model authority determination and element-by-element comparison when the model can be opened in a compatible, functioning Revit runtime.
10. Improve final-property street/elevation presentation; current R20 contextual street views still have foreground canopy occlusion.

**No engineering, owner, zoning, CDOT, permit or construction approval is claimed.**
