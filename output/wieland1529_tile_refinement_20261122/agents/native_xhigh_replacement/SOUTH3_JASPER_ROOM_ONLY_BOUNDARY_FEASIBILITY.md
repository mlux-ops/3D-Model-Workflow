# South Bath 3 R05 Jasper room-only wall — independent native feasibility

**2026-11-22 America/Chicago | Independent reviewer worker-21 | Read-only**

**VERDICT: STOP — NO ACCEPTED ROOM-ONLY SOURCE POLYGONS.** The fourteen proposed source triangles on shared wall IFC | IfcWall | 10870528 cannot be positively confined to the South Bath 3 visible room portion by whole-polygon material assignments without affecting outside regions. The existing source model has **zero of fourteen** candidate triangles entirely contained within the nominal Bath 3 Y/Z bounding window. No Jasper shader operation, Blender material assignment, geometry edit, render, construction clearance or diagnostic authorization is warranted by this report. **Accepted face IDs: NONE.**

## Exact source provenance

Immutable source South r01 Blender 5.3 SHA-256 **fb92a759e20db449eca066be59c1e17d97fc50d450e2b5e1e934de5594831864** verified after probe; North r01 **76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d** also unchanged. Existing author sources independently inspected: South Bath3 R05 geometry receipt SHA **a6f37ca32b3a4c65279d9268062353763b5b6d0ef2aed7d1bfa70870da5b91fc**; original South face-subset R03 SHA **4efc536d0a82d801f9c4b837f1a5a7a66ec0e6ffce14e524fa1fe60ca3572533**; original South native summary SHA **9b7259e3f0377c1960336c838698cdc763fccbcdc8b81e740786beff734fbdc2**; native surface supplement SHA **a93675a83e45e1a48c9ab8b2f202a8eff2120a831ffde07dd76b7d71fa2d910f**.

Before probing, OS inspection confirmed only the user Blender UI **PID 20288** active, no background Blender integrator. One separate serial **read-only** Blender 5.3 background process with factory startup and autoexec disabled opened the immutable South r01, inspected actual 14 polygons and cast 77 source rays, **exited code 0**, without saving or modifying any model, renderer, shader, material, or camera. After exit only PID 20288 remained. Independent full receipt: agents/native_xhigh_replacement/SOUTH3_JASPER_SOURCE_BOUNDARY_PROBE.json SHA-256 **c798518534fa59781dbf42a67c6c0ce819a64537b952dea38059dbb6279a4435**. The probe source is agents/native_xhigh_replacement/probe_south3_jarvis_readonly.py. Receipt contains all original polygon world vertices, bounding boxes, slots and individual ray hits.

## Exact polygon classification

Source wall room-facing plane X **−1.225654602 m**, normal **−X**. Shared host spans Y **14.490509–24.771158 m**. Nominal room planning window Y **16.201599–17.722900 m**, Z **8.534429–11.325224 m**. These are *model planning bounds*, not confirmed finished substrate extents.

| Source face | Original slot | Y bounds (m) | Position versus nominal room |
| --- | ---: | --- | --- |
| 133 | 2 | 14.4905–16.9289 | Y crosses start; Z crosses ceiling |
| 135 | 2 | 14.4905–17.6401 | Y crosses start; Z crosses ceiling |
| 136 | 2 | 14.4905–18.0465 | Y crosses both ends; Z crosses ceiling |
| 139 | 2 | 15.9129–16.9289 | Y crosses start; nominal Z inside |
| 140 | 3 | 15.9129–16.9289 | Y crosses start; nominal Z inside |
| 141 | 2 | 14.8969–16.5225 | Y crosses start; Z crosses floor |
| 142 | 2 | 15.9129–16.9289 | Y crosses start; Z crosses floor |
| 143 | 2 | 16.5225–17.6401 | Y inside; Z crosses floor |
| 144 | 2 | 17.6401–18.0465 | Y crosses end; nominal Z inside |
| 145 | 2 | 17.6401–18.0465 | Y crosses end; nominal Z inside |
| 147 | 2 | 17.6401–18.8593 | Y crosses end; Z crosses floor |
| 148 | 2 | 16.5225–18.8593 | Y crosses end; Z crosses floor |
| 199 | 2 | 14.4905–24.7712 | Spans many rooms; Z crosses ceiling |
| 200 | 2 | 14.4905–19.0625 | Crosses both ends; Z crosses ceiling |

**13/14** original faces cross the nominal Y boundary; remaining **143** is below or across sampled floor height (Z8.0264–8.6360 versus room floor Z8.5344). **10/14** cross nominal Z boundary. No intact triangle is positively room-only in Y and Z together. The triangles are not separately room-mapped panels. Faces **139/140** have different source slots **2** (South living recess-only charcoal lining) and **3** (warm-white fallback), within the same plane, with portions before the Bath 3 Y start. Changing original shared material datablocks or entire object slots would affect other faces. Even polygon-specific whole-triangle changes would spill outside the intended zone. Therefore **no accepted candidate indices**, notwithstanding that source pixels may show portions of these triangles from the bathroom.

## First-hit ray/adjacency test

The source-only probe cast **77** +X rays from X−1.82 m at Y stations **15.95,16.205,16.35,16.55,16.85,17.10,17.42,17.65,17.72,17.85,18.10 m** and Z levels **8.58,8.95,9.20,9.70,10.40,11.15,11.34 m**, all objects and visibility unchanged. **30** first hits were the target shared wall, including **23** inside the nominal room window and **7** outside its Y limits. Interior first-hit wall faces were **139,140,144,145**: for example at Y16.205–16.55/Z9.2–11.15, faces139/140; at Y17.65/Z8.95–11.15, face144; Y17.72/Z11.15, face145. Those visible source faces all cross Bath3 Y boundaries, so ray visibility **does not** establish positive material isolation.

Other first hits: **12** retained South linen sheer, **10** existing door 28×96 in-unit 15, **8** GWB ceiling 17, **2** GWB ceiling 16, **7** baseboard, **3** actual original countertop, **5** misses. Thus actual door, ceiling, baseboard, stone and curtain geometry obstructs portions of the wall; proposed nominal room limits are not confirmed visible tile stop lines. Ray sampling is finite and does not simulate refractive/transparent visual appearance.

R05 source AABB notes counter extends **~26.83 mm** beyond the infinite backing-wall plane. This is *not* a validated stone-to-tile or adhesive clearance, and the original basin/faucet remain fixed. The original door Y **17.69725–17.86871 m** straddles the Bath3 nominal end. The local named/AABB search did **not** positively identify an attributed Bath3 mirror; this does not prove the mirror absent. Mirror mount/outline, casing, glazing/window returns and exact visible perimeter still require independent evidence. No fixture may be moved or reshaped to accommodate a finish.

## Feasibility conclusion and gate

**FAIL for whole-original-polygon selection as room-only Jasper dry wall; STOP and preserve original.** A topology-neutral procedural spatial mask *might* isolate a room bounded region in a future separate task, but this review has neither tested nor authorized such a mapping. It would first need positively proven wall plane and door/window/casing/opening clip polygons, shared shader-mask precedence, cross-room material user isolation and evaluated before/after visibility, mirror/stone actual mounting and geometric contact. Conversely splitting these triangles to make room-only geometry would change topology and exceeds this task. No technical tile-buildup or finished-face details are proven.

Keep R05 Jasper **concept-only / HOLD**; no source-native change, new room-only face ID allowlist, tile specification, schedule edit, wet assembly, actual rim/drain resolution, procurement decision or owner release follows. The modeled South Bath3 tub versus scheduled point drain is an independent unresolved HOLD.
