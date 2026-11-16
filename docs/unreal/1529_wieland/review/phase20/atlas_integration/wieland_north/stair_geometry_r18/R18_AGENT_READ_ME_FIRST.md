# North stair R18 — one bounded Wall114 proof

**Status:** Source XYZ modification **HOLD**. Native R17 found **0/24** offsets with both full-body clearance and foot support; source R14/R15 files unchanged. R18 has **not** been run in Unreal.

**Cause:** Wall-clear X moves hit an actual lower horizontal stair surface **Z=-103.69 cm**, 21.81 cm below the original supported upper tread **Z=-81.88 cm**; native upward normals are **+1.0** even though actor names contain `Riser`. DX=-5 cm reaches an edge but not a five-frame supported transition; Y-only cannot clear Wall114. Read `R18_R17_WALL114_NATIVE_FAILURE_AUDIT.json` for all 24 offsets and five stations.

**Only new hypothesis:** Keep original camera XY unchanged. Test eye target Z=**78.12 cm** (measured upper tread -81.88 + source 160 eye offset) during f1075–1079, with smooth 1068–1082 ramp and a maximum original-to-trial increase **5.13 cm** at f1075. This source-grounded *diagnostic* is fully described in `R18_WALL114_SINGLE_Z_PROBE_INPUT_HOLD.json`. It is not a new owner route or a safe walkway claim.

**Prime's one read-only native call:** `R18_PRIME_NATIVE_WALL114_SINGLE_Z_READ_ONLY.py` in idle UE5.9 map `/Game/Wieland1529/L_Site_M4`. Expected exclusive result `R18_WALL114_SINGLE_Z_NATIVE_RESULT.json` here. Script checks native source/input checksums, all **16 consecutive frame sweeps**, actual 19 cm radius full-body collision versus original, tread support at each frame start/mid/end, normal z ≥0.6, overhead eye+80cm and camera step ≤3.5 cm/frame. No UE modifications, renders, saves, or source-file writes.

**If any gate fails:** HOLD XYZ, report the first exact failing frame/hit; do not repeat a grid search. **If locally clean:** HOLD global film and route until full connected-source clearance and actual native stair composition are proven. The R17 report has the executed-receipt addendum.
