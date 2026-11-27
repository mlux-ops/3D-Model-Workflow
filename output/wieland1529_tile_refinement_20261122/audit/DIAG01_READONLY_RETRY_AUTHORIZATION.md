# DIAG01 changed-method read-only preflight — one recovery authorization

**Date:** 2026-11-22, Chicago | **Status:** `AUTHORIZED ONLY FOR SECOND READ-ONLY OPEN`

## Verified need for a changed method

The first authorized background-open receipt `agents/xhigh_visualization/evidence/DIAG01/DIAG01_NATIVE_PREFLIGHT.json` failed closed on `len(bpy.data.objects)==5059`, after source file opening and preliminary face checks but **before** recording actual datablock count or testing camera visibility. Original North SHA-256 was confirmed unchanged; no save/render/material/camera edit occurred. Keep the first receipt/log **unaltered**.

Worker18's documented `COUNT_SEMANTICS_CAUSE_ANALYSIS.md` establishes that 5,059 originates from `scene.objects` in earlier native inspection, while `bpy.data.objects` also includes objects owned by other scenes or unlinked datablocks and has no independently received historical numeric value. Prime separately parsed `agents/visualization/evidence/r01/North-native-baseline.json` and verified that its `objectStates` is a dictionary of **exactly 5,059 scene-object names/state records**. A data-object total cannot be equated with that known scene count without an actual partition comparison.

## Exactly one additional Blender 5.3 read-only open, no more

Authorized worker: **worker-18, GPT-6 Extra High sole integrator**. Reopen the same immutable North r01 with `--factory-startup --disable-autoexec`, run a corrected **read-only** script that:

1. Rehashes original North r01 before/after and confirms `76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d`.
2. Asserts `len(scene.objects)==5059` and complete exact **scene object-name set equality** against frozen baseline `North-native-baseline.json.objectStates`, not only the count. Records all `bpy.data.objects` count and data-only object names, verifies scene subset and exact partition without inventing an archived data count.
3. Verifies six precise west/back/east N3 shower mesh triangles/material slots, exactly three pairwise-disjoint two-triangle sets, original Emerald users and immutable glass/metal/fitting slots, 46 North fixture assemblies, source 49 camera identities and original light count. No material reassignment or user-graph edit.
4. Reads but never alters all 28 view/camera-manifest records, including six r02 framing overrides. Tests at least two potential doorway-side supplemental view positions through **geometric rays only**, with no temporary camera object and no render. Reports obstruction limitations; don't claim full-room visual proof merely from one center-point ray.
5. Creates only a **new** `DIAG01_NATIVE_PREFLIGHT_R02.json` and `DIAG01_BLENDER_STDOUT_R02.log` under worker18's `agents/xhigh_visualization/evidence/DIAG01/`, never replaces the original failure artifacts or any shared source. Save exact input hashes and reasoned GO/NO-GO.

**No source or derivative .blend save, shading/color/material edits, photo texture mapping, rendered frame, camera object, fixture/vanity/stone/geometry adjustment, live Revit/Smartsheet mutation, or second retry is authorized.** Existing Blender UI PID20288 must not be terminated/restarted. Run one background process at a time; stop if unrelated heavy renderer is active.

Only after successful read-only evidence and separate prime written material-diagnostic scope may the team make a new versioned .blend with **flat** source-color proxies. This recovery grant is NOT that authorization.
