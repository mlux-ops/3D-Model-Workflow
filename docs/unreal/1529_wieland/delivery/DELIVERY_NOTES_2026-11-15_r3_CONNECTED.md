# 1529 N. Wieland — Phase 20 connected walkthroughs (r3 Connected)

## Owner's final presentation requirement

Two continuous walking-camera sequences through the actual Unreal Engine 5.9 building model:

1. Basement to first floor to second floor, including traversed stair connections.
2. Third floor to fourth floor to roof deck, including traversed stair connections.

Delivered films must be H.264 MP4 at 1920 x 1080, constant 23 fps. The native Unreal camera sequences and 30 fps master files, all six original owner floor-route JSONs, previous five separate 23 fps floor films, and earlier Phase 20 scene/still assets are preserved unchanged.

## Scene change

The obstructing roof-deck near-field tree VT_T02 in `/Game/Wieland1529/Vegetation/L_Vegetation` was hidden in game, its mesh component visibility disabled, and this exact vegetation sublevel saved. The tree geometry has not been deleted. Other vegetation and interior Oak_Canopy finish panels were not altered. The native save receipt is `delivery/connected_tree_removal_R01.json`.

## Camera paths and acceptance

The original owner's seven independent video arrangement has been superseded by two continuous multi-floor films. The final camera-source candidates are `R05 North Triplex Basement First Second Bathroom Focus.json` and `Third Fourth Roof Smooth R06 Bathroom Focus.json`. The former mirrors the original SOUTH basement walking route into the NORTH unit before rising through the NORTH stair flights A/B, preserving unit continuity. A separate optional SOUTH triplex route exists as a copy but is not silently spliced through the party wall. The latter preserves SOUTH penthouse floors and mirrors actual measured NORTH stair tread samples across the documented party plane X = -754.38 cm into SOUTH penthouse stair C/D locations. Original owner paths and R01 diagnostic films are read-only and protected. Both candidate routes use actual bathroom-facing stationary look sequences (vanity, mirror, wall sconce, shower surfaces, slow exit), and the lower tour has basement recreation cabinetry and laundry washer/dryer/cabinet beats.

The saved Unreal scene was additionally modified with newly authored 101.6 mm (4 inch) clear-opening trimless downlight geometry (flush plaster transition, recessed dark baffle, warm diffuser). A native source-preserving application installed 93 replacement assemblies using existing Revit source can coordinates and existing light emitters, plus two guarded 2F infill downlights with 3000K spot emitters. Existing source assets were kept for rollback and the two unrelated glass material instances were not saved. The ceiling-contact preflight withheld the remaining uncertain fixture positions; no blanket lighting grid was invented. Audit: `review/phase20/atlas_integration/wells_north/lighting_r04/trimless_4in_apply_batch_007.json`.

**Release gate:** An automated `check_sight()` result of zero refusals is insufficient to validate stair segments, because that checker intentionally excludes stair and lift traversal. Each floor transition must be inspected in native rendered frames for actual geometric and visual continuity, including no prolonged wall/soffit clipping, sudden vertical camera jump, or traversal through glazing or slabs.

Both earlier R01 renders are unreleased diagnostics: native stair frames 815 and 886 (Basement to First), 2666/2782/2850 (First to Second), upper Third-to-Fourth frames 1591–1904, and Fourth-to-Roof frames 3249–3620 showed sustained wall/soffit-dominant images. Those R01 transitions are rejected. The new R05/R06 paths separately passed the live Unreal walking **and stair-inclusive eye-level trace**, zero refusals over 7696 and 6239 planned native frames. This verifies obstruction checks, not the full visual quality of the actual corrected footage. The corrected films must still be rendered, the physical staircase contacts visually accepted, and the final 23fps MP4 receipts validated before connected r3 can release.

Updated roof-deck imagery must reflect the saved tree visibility change; previous D1 and D1S panoramas predate this edit and must be labeled historical if included.

## Existing Phase 20 architectural context

The current model includes targeted copied-façade refinements at 1438, 1446, 1448 N. Wieland and 1448, 1539, 1562 N. Wells, original source meshes preserved. The established skyline contains 27 labeled landmarks. Existing Phase 20 1920 x 1080 stills and panoramas are retained; no atlas photograph is distributed as an asset or texture. Geometric details outside verified survey evidence remain approximations. The physical demolition condition at historical 1527 and 1531 N. Wieland remains unverified.

## Delivery integrity

Only fully rendered and independently verified films are eligible. Release receipts must match source route SHA-256, actual 30 fps H.264 master, 23 fps delivery SHA-256, FFprobe video dimensions and exact frame rate, original walking duration, and explicit stair-transition acceptance. The connected r3 package must include a local HTML video player with two playable videos. The previous r2 delivery remains valid until the new cloud package has been uploaded and independently verified. Local copy or sync-folder appearance alone does not verify Google Drive completion.
