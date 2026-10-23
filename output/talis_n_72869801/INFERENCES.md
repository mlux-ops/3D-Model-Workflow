# Inferences and source conflicts: Talis N bar faucet 72869801

Sources (copies in `references/talis_n_72869801/`):
- `hruh1222_assembly_instructions_72869XX1.pdf`: hansgrohe assembly instructions; page 5 holds
  the dimensioned drawing "Talis N U-Style Bar Faucet 72869XX1" (side and front views); page 2
  the hole size and deck thickness table.
- `hpr10094_product_render_72869801.png`: the product page render of 72869801 (Steel Optic).
- Product page (read in the browser, 2026-10-23): finish Steel Optic, model 72869801,
  swivel range 150 deg, aerated spray, deck-mounted, 1.5 GPM, ceramic cartridge, G 3/8 hoses.

Resolved option: the linked page is 72869801, finish Steel Optic (finish code 801). The drawing
covers 72869XX1, which is every finish of the same body.

## Units

The drawing is German: mm is primary, the inch value a rounded conversion. Every pair that
disagrees by more than the 0.025 in acceptance tolerance uses the mm value:

| Callout | inch value | mm value used | difference |
|---|---|---|---|
| shank length below the deck | 3 1/8 in = 79.4 mm | 78 | 1.4 mm |
| riser axis to hub rear | 1 3/8 in = 34.9 mm | 36 | 1.1 mm |
| lever top, upright | 7 1/4 in = 184.2 mm | 185 | 0.8 mm |
| lever top in the other view's tilted position | 5 5/8 in = 142.9 mm | 144 | not modelled |
| shank diameter | 1 3/8 in = 34.9 mm | 34 | 0.9 mm |
| base flange width | 1 3/4 in = 44.45 mm | 45 | 0.55 mm (inside tolerance) |

## Reading the drawing

- **Flange, not body.** The 2 1/8 in (54 mm) and 1 3/4 in (45 mm) arrows end on the base flange
  outline. The column above the flange is the 25 mm riser plus a rear extension: at 8x the rear
  edge runs from 25.4 mm behind the riser axis at the deck to 21.6 mm at z = 67 mm, and the
  front view shows the body exactly as wide as the riser (25 mm). Revs 1-2 lofted that taper.
  Rev 3 (USER REVIEW: no taper visible on the render): a straight 25 mm stadium extrusion with
  its rear face vertical at 23.5 mm, the mean of the two drawn values.
- **Reach.** 152 mm is riser axis to outlet axis; 165 mm runs to the front of the outlet. The
  model's outlet front sits at 164.42 mm, which is inside tolerance and follows from the 152 mm
  reach, the 25 mm tube and the 9 deg leg; it was not forced.
- **Spout.** One sweep: riser, 30 mm centre-line bend, a run rising 14.6 deg toward the front,
  30 mm bend, 9 deg outlet leg. The run height is solved so the spout top is 305 mm; with 30 mm
  bends it then passes 272 mm at u = 31.7 mm, the height read off the drawing, so the bend radius
  is cross-checked rather than guessed.
- **Swivel seam** at 123 mm (DRAWING): the fixed riser and the swivel spout are separate solids
  meeting there, which shows the fine line seen on the render. No groove modelled.
- **Hub.** Diameter 40 mm and axis height 89 mm scaled from both views; the axis sits 16 mm behind
  the riser axis so the rear is the published 36 mm. The round cap face is 19 mm left of the
  riser axis (DRAWING); the handle end reaches the published 63 mm on the right.
- **78/60 above the deck.** On the side view the 3 1/8 in (78 mm) and 2 3/8 in (60 mm) callouts
  above the deck are lever-tip offsets in two lever positions, not body sizes. Below the deck the
  same numbers are the shank length and the maximum deck thickness.

## Lever position (PHOTO over drawing default)

The drawing shows the lever solid in a tilted position (top 6 1/8 in, 155 mm) with the upright
position dashed (top 7 1/4 in, 185 mm). On render hpr10094 the lever top sits at 186 mm when
scaled by overall height (deck line 1705 px, spout top 373 px, lever top 890 px), so the render
shows the upright position. The model uses the upright lever (top 185 mm, gated); the 155 mm
tilted position is recorded, not modelled.

## Handedness and frame

Family frame: origin at the hole / riser axis on the countertop; spout toward -Y (the user);
lever handle on +X (the user's right seen from the front); round cap on -X.
Evidence: the page-5 front view shows the lever to the right of the riser; on the render the
camera is front-left (the cap face is toward the camera, spout to image right, hub end and lever
to the right of the riser), which places the cap on -X and the lever on +X. The hub sits behind
the riser on both.

## Lever along the hub (USER REVIEW, rev 2)

Rev 1 put an 8.5 mm bar at 38-46.5 mm, inboard of the groove, from my reading of the render.
The reviewer corrected it (2026-10-23): the lever sits on the far edge of the hub cylinder, so it
turns the end of the cylinder, and the bar is thinner. Rev 2: the turning handle end runs from the
groove (46.5-47.5 mm) to 63 mm, and a 6 mm square bar stands flush with its outer end at 57-63 mm.
That agrees with the drawing's front view (bar at 54-62.5 mm). Rev 3 (reviewer: "wider and 30
percent slimmer - its not a square"): a flat bar 4.2 mm along the hub axis by 9 mm across, outer
face flush at 63 mm (58.8-63 mm). Gated: thickness 4.2, width 9, outer face 63, top 185 mm.

## Spout run angle (USER REVIEW, rev 2)

The drawing scales the top run at 14.6 deg. The reviewer judged that too close to parallel with
the deck against the render. Rev 2 uses 22 deg, with the 305 mm top, 213 mm outlet, 152 mm reach
and 9 deg leg still fixed, so the front bend stays put and the rear bend drops from about 270 mm
to 256 mm (centre line). The angle is one constant (`BRIDGE_DEG`) if it needs another step.

## Inferred (not published, not measurable)

- Edge breaks: 1.5 mm chamfers on the cap, the handle end and the flange top.
- Flange 6 mm thick; aerator insert 19 mm inside a 3 mm rim, face 0.5 mm recessed.
- Below-deck: only the 34 mm x 78 mm shank is modelled, as a visibility-switchable part
  (`Show Mounting Shank`, instance, default Yes). Supply hoses (820 mm) and the mounting set
  are not modelled. No MEP connectors.

## Finish

Steel Optic RGB (150, 145, 141), glossiness 0.55, reflectivity 0.30 / 0.70: the mean of the
40th-percentile samples on the riser and lower body of render hpr10094. Render-derived, not
measured optical data. The render's brushed grain is not modelled (no bitmap). Aerator and
mounting-hardware colours are inferred.
