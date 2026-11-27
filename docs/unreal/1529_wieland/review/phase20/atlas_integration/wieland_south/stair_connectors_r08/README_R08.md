# R08 upper stair connectors — HOLD pending source and live proof

**Assigned scope:** Third→Fourth point **220→221** (reported 210.8 cm horizontal gap, eye Z 1339 cm) and Fourth→Roof point **366→367** (reported 236.8 cm backward gap, eye Z 1339 cm). Original owner/R06/R07 routes, bath look sequences, and all Unreal state remain untouched.

## Evidence available in this checkout

- `review/phase11/paths/stairs.json`: grid of true native collision elevations, sampled every 20 cm. Third→Fourth box (`C_3_to_4`) x -890…-770 cm, y -1120…-660 cm; Fourth→Roof box (`D_4_to_roof`) x -1410…-1010 cm, y -1120…-860 cm. These support elevations, not a current 2026 R07 corridor verdict.
- `review/phase11/paths/penthouse_route.json`: measured third stair upper landing (-890,-1062,1179) → (-905,-1060,1179) → (-940,-1060,1178.6), and fourth-floor path leading to the roof stair base (-985,-995,1178.6) → (-985,-980,1179). With a 160 cm eye offset these are approximately Z 1339 cm.
- `review/phase11/paths/penthouse_probe.json`: 464 native samples, 0 floor misses, 1 discontinuity at roof deck (not 4F connector), and **one** blocked actor at the exterior patio door at route-distance ~3511–3529 cm. The recorded fourth-floor interior path has no reported sweep blocks.
- `review/phase11/paths/penthouse_move_probe.json`: one blocked actor, again the patio door at frames 596–601.

The specified `review/phase20/atlas_integration/` tree was **absent** on initial inspection of this mounted working copy, as were the R06 original, R07 Upper Stair Focus candidate, and R05/R06 native QA sheets. This R08 folder was created under the exact requested parent path. The R07 endpoints cannot be mapped to the Phase11 walkable positions without the missing route file.

## Native read-only verification and copy-only build

1. In `R08_PROBE_CONFIG.json`, set `source_route` to the **exact** fully qualified existing R07 Upper Stair Focus JSON (not the R06 original). This file must expose its ordered camera points as a top-level `points` list. Do not guess the name or the coordinates.
2. With the intended UE5.9 level already loaded, prime can execute `probe_upper_connectors_R08.py` in the editor's existing Python execution interface. It reads the Phase11 measured interior route, matches each R07 endpoint to the same 4F floor within 35 cm, builds a candidate chain of its measured 10 cm stations, checks current floor support and 12 cm swept-sphere corridor continuity, and writes `R08_NATIVE_PROBE.json` **only in this folder**.
3. If and only if that report marks **both** connectors `PASS_CANDIDATE_ONLY`, run `python build_upper_route_R08.py` from the repository. The builder checks the R07 file digest and preserves all owner point values and all other JSON fields, including `look_sequence`. It refuses unknown point schemas, indexed route metadata, changed inputs, or any existing R08 candidate. It adds measured interior points without editing R07.
4. Prime still needs to inspect stair direction/pitch, stair tread visuals, landing clearance and bathroom vanity/sconce/shower turn sequences in a new native render. A successful floor/line trace is a geometry gate only.

**Current status:** `R08_STATUS.json` = `HOLD_MISSING_SOURCE`. No R08 route candidate exists, no original point indices were changed, and no live Unreal trace was performed in this worker turn. This is the required fail-closed decision while source evidence is unavailable.
