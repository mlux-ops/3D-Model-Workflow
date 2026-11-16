# R04 — Two triplex basement-to-second-floor route candidates

**Status:** Copy-only route geometry complete for **both** units. No Unreal was called and no owner route was modified. Prime owns all native import, render and clearance review.

## Copy-ready deliverables

All files are in `docs/unreal/1529_wieland/review/phase20/atlas_integration/evidence_qa/basement_paths_r04/`:

| File | Use |
| --- | --- |
| `R04_North_Triplex_Basement_First_Second_Copy.json` | **Priority candidate**: North basement mirrored from the real South basement tour; ascends North stair A, tours North 1F, ascends North stair B, tours North 2F. |
| `R04_South_Triplex_Basement_First_Second_Copy.json` | Independent South unit: original South basement, **mirrored South stair A**, mirrored North first-floor traverse in South unit, mirrored South stair B, and mirrored North second-floor traverse in South unit. |
| `build_basement_units_r04.py` | Recreates candidates from immutable owner originals and real Phase11 stair probes. |
| `R04_Basement_Unit_Routes_Manifest.json` | Exact source paths/hashes, point counts, party-wall check results, occupancy-map waypoint flags and geometric holds. |
| `inspect_path_inputs.py` | Source inventory tool; reads only. |

**PRIME DELIVERY CHOICE:** Use the **North** route for the principal connected basement→first→second walkthrough, preserving the owner's existing two-main-films delivery structure. The matched **South** route is an independent optional take, not a requirement to create another film. **Do not concatenate these two routes into one actor sequence.** If both units are ever shown, use a clearly separated cut. No opening through X = -754.38 cm has been evidenced, so a purported continuous interunit physical walk is expressly held.

## Exact construction

- Party wall / mirror: `PARTY_X = -754.38` cm, `x_mirror = 2 * (-754.38) - x`, from `tools/wieland_interiors.py`. Mirroring changes X alone; Y and floor datum are unchanged.
- Lower-level authored **South** tour: `owner_review/paths/Basement Tour.json`. Lower points 0–40 are retained; the original last points 41–44 turn toward the party wall and are omitted to use a direct, short *same-unit* approach to the measured stair foot. No source modified.
- Owner **North** first and second floor path points: `owner_review/paths/Basement First Second Smooth R02.json`; only `first_floor` and `second_floor` records are reused. The prior R02 basement→first connector is rejected because it jumped through the wall. Owner original `First Floor.json` and `Second Floor.json` are retained as provenance.
- Phase11 measured stair geometry `review/phase11/paths/triplex_legs.json`: ascending L→1 uses leg index **5**, ascending 1→2 uses reversed descending leg **1**. Camera eye = tread floor elevation + **160 cm** (sampled tread Z -152 → 203 → 528 cm, camera Z about 8 → 363 → 688 cm). Stairs follow every measured X/Y vertex, including their turns; no straight-line interpolation between whole floors.
- Original lower camera eye is 10 cm, consistent with Phase11 lower finished floor -152.4 cm plus ~160 cm eye. Original owner route positional metadata and first/second-floor focus looks are copied. New `look_sequence` holds at rec-room cabinets, washer, dryer position and laundry cabinets for readable duration; camera translation remains zero for each stage in `tools/wieland_paths.py`.
- After closing a stair flight, the landing-to-room path is labeled `walk` (last stair vertex is the landing).
- Both candidate routes contain **274 positions**. Max direct waypoint gap ~**193.44 cm**; paths are resampled/smoothed by owner planner. No waypoint or direct focus target lies across the party wall. Closest authored waypoint is about **40.62 cm** from the plane; this is a location-only bound and does not certify 30 cm lateral body clearance after spline smoothing.
- **Exact measured stair joins:** basement final authored point to correct lower stair foot **52.575 cm**; lower-stair top to first-floor start **0.0 cm**; first-floor end to upper-stair foot **0.0 cm**; upper-stair top to second-floor start **0.0 cm**. Stair A uses **16** measured treads; stair B **15**. Camera heights at their landings are **8, 363, 688 cm**, respectively, versus Phase11 finished-floor heights **−152.4, 203.2, 528.3 cm**; resulting camera eye heights are 160.4, 159.8, 159.7 cm above finished floors (rounding from whole-cm stair probes). These are recorded in each route and the manifest.

## Architectural focus stages and confidence

- **Rec-room CABINETS:** two stationary camera target stages near the cabinet-facing view directions that were already in the owner's original basement route (visible targets near South X -180 to -221, Y -2164 to -2230 cm). The **exact cabinetry instance and mesh bounds remain unverified** because several casework actor transforms in the exported snapshot sit at a model/world parent origin.
- **Laundry WASHER:** South actual snapshot instance `Plumbing_Fixtures_Washer_PW_6080_Miele_Drain_Pump_8` at (-169.484, -1498.427, -152.4) cm; North counterpart `...Drain_Pump_7` at (-1339.448, -1501.121, -152.4) cm. Mirroring the South fixture X gives -1339.276, agreeing with North actual washer within about 3 cm in plan. Focus direction is grounded in this genuine lower-floor object position.
- **Laundry DRYER:** no actual `dryer` actor label surfaced in the existing read-only scene snapshot; the target adjacent to South washer (-244, -1498) cm and its mirrored North counterpart are **clearly inferred**, pending cabinet/appliance-instance/bounds evidence.
- **Laundry CABINETS:** provisional wall-facing target at South (-290, -1540) cm (mirrored North). A `Casework_Casework` set exists in both source levels, but the exact physical mesh bounds are not in the current scene receipt. **Do not call the hit confirmed** until its exact reference is exported.

## Geometric and scene holds

1. **Interunit connection unproven:** there is no verified legal or physical opening through the party wall. The two candidate routes are physically distinct captures and must be joined by an editorial cut.
2. **Stair geometry proven only for North Phase11:** mirrored South treads follow `wieland_interiors.py`'s mirrored design system, but actual South live stair, railing, and soffit clearance still requires prime's native readback. No teleport path crosses from North to South.
3. **Phase11 grid source:** `map_L.json`, `map_1.json`, `map_2.json` are used to flag authored floor waypoints. Their 10 cm cells do not constitute continuous swept-person clearance, and a clear waypoint can hide an obstruction between waypoints or after spline smoothing. The two paths' corresponding North-reference floor waypoints have **zero wall labels at their centers**; non-wall fixture labels can appear, as recorded in the manifest. This cannot certify no collision in a native scene.
4. **Cabinet and dryer positions:** owner review room look targets support intended camera direction; actual cabinetry/dryer geometry remains pending. Priority is to aim at the confirmed washer, then show adjacent appliance and cabinet context slowly.
5. **Eye-height and camera:** numerical stair points are floor elevations plus 160 cm, with each tread vertex used; final camera centerline and heading must remain collision safe, particularly where the route comes within 40.62 cm of the party wall.
6. **Floor continuity:** North route remains `x < -754.38` at all points; South remains `x > -754.38`. Each progresses from its basement to its own 1F then 2F, with no vertical teleport.

## Planner/import usage

The candidates follow the owner's path JSON structure with `name`, `version`, `fps`, `speed_m_per_s`, `quality`, `look_ahead_cm`, `look_tau_s` and `points[]`, where each point has `plan`, `x_cm`, `y_cm`, `z_cm`, `pause_s`, and `look`. `segment:"stair"` applies to measured stair steps. New `look_sequence` is consumed by `tools/wieland_paths.py` (stationary camera target stages with `duration_s`). The extra per-point source and focus annotations are archival and ignorable by the path planner.

The **prime** can copy the candidate JSON into the owner's active path location under distinct R04 filenames, and use the existing path planner/render workflow. Original R01/R02 JSON files remain intact.
