# 1529 N. Wieland — Phase 20 connected walkthroughs (r3 Connected)

## Owner's final presentation requirement

Two continuous walking-camera sequences through the actual Unreal Engine 5.9 building model:

1. Basement to first floor to second floor, including traversed stair connections.
2. Third floor to fourth floor to roof deck, including traversed stair connections.

Delivered films must be H.264 MP4 at 1920 x 1080, constant 23 fps. The native Unreal camera sequences and 30 fps master files, all six original owner floor-route JSONs, previous five separate 23 fps floor films, and earlier Phase 20 scene/still assets are preserved unchanged.

## Scene change

The obstructing roof-deck near-field tree VT_T02 in `/Game/Wieland1529/Vegetation/L_Vegetation` was hidden in game, its mesh component visibility disabled, and this exact vegetation sublevel saved. The tree geometry has not been deleted. Other vegetation and interior Oak_Canopy finish panels were not altered. The native save receipt is `delivery/connected_tree_removal_R01.json`.

## Camera paths and acceptance

The original owner's seven independent video arrangement has been superseded by these two multi-floor sequences. New copied paths use 1.2 m/s walking speed, 175 cm look-ahead, and 1.05 s angular smoothing. Original owner paths are read-only and protected. Original shower-crossing segments from Second and Fourth Floor were bypassed only in new route copies.

**Release gate:** An automated `check_sight()` result of zero refusals is insufficient to validate stair segments, because that checker intentionally excludes stair and lift traversal. Each floor transition must be inspected in native rendered frames for actual geometric and visual continuity, including no prolonged wall/soffit clipping, sudden vertical camera jump, or traversal through glazing or slabs.

The first R01 render is an unreleased diagnostic: native stair frames 815 and 886 (Basement to First) and 2666, 2782, 2850 (First to Second) showed sustained wall/soffit-dominant images. Those transitions are **not accepted** without revised route and visual verification. R01 footage must not be mislabeled as final solely because the encoder succeeds. Any corrected routes must have separately named R02 files and receipts. The second R01 route's Third-to-Fourth and Fourth-to-Roof transitions also require native-frame review.

Updated roof-deck imagery must reflect the saved tree visibility change; previous D1 and D1S panoramas predate this edit and must be labeled historical if included.

## Existing Phase 20 architectural context

The current model includes targeted copied-façade refinements at 1438, 1446, 1448 N. Wieland and 1448, 1539, 1562 N. Wells, original source meshes preserved. The established skyline contains 27 labeled landmarks. Existing Phase 20 1920 x 1080 stills and panoramas are retained; no atlas photograph is distributed as an asset or texture. Geometric details outside verified survey evidence remain approximations. The physical demolition condition at historical 1527 and 1531 N. Wieland remains unverified.

## Delivery integrity

Only fully rendered and independently verified films are eligible. Release receipts must match source route SHA-256, actual 30 fps H.264 master, 23 fps delivery SHA-256, FFprobe video dimensions and exact frame rate, original walking duration, and explicit stair-transition acceptance. The connected r3 package must include a local HTML video player with two playable videos. The previous r2 delivery remains valid until the new cloud package has been uploaded and independently verified. Local copy or sync-folder appearance alone does not verify Google Drive completion.
