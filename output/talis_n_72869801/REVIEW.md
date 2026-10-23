# Visual review: hansgrohe Talis N bar faucet 72869801, Steel Optic

Visual verdict: ACCEPTED

The technical gates passed (verifier exit 0; rev 1 at 2026-10-23 05:39 UTC, rev 2 at 05:49 UTC, rev 3 after it). That is not
a visual pass. The reviewer named by the user records the verdict here, in their words; nothing
is written into `validation.json`. The packager refuses until the verdict line above reads
ACCEPTED.

## Comparison sheets

- `evidence/COMPARE_side_drawing_overlay.png`: page-5 side view (red) over the native Isolated
  Side export at the same mm per pixel, deck and hub rear aligned. Orthographic against
  orthographic, so this is the proportion check.
  Rev 2: the top run is steeper than drawn (22 deg against 14.6 deg, reviewer's request), so the
  grey rear bend sits about 14 mm below the red one; the front bend, outlet and riser stay on the
  red outline.
- `evidence/COMPARE_front_drawing_overlay.png`: page-5 front view (red) over Isolated Front,
  deck and cap face aligned. Rev 3: the 4.2 mm lever bar stands at the outer end (58.8-63 mm),
  inside the drawn bar (54-62.5 mm); hub, cap, riser and the 63 mm handle end match.
- `evidence/COMPARE_photo_vs_revit_oblique.png`: render hpr10094 beside Isolated Photo Oblique
  Realistic, model cut at the flange bottom (detected row; the render has no shank).
- `evidence/COMPARE_photo_vs_revit_oblique_shaded.png`: same, shaded export.

Other exports: `evidence/TalisN_Isolated - 3D View - Isolated {Front, Side, Top, Photo Oblique,
Rear Oblique, Photo Oblique Realistic}.png` and `evidence/TalisN_Hosted - 3D View - Hosted On Counter.png`.

## What to look at

- Proportions, not absolute size: the render is a perspective camera; the Revit views are
  orthographic, so the near parts of the render look larger.
- Lever: upright (closed) position, on the user's right; round cap on the left.
- Rev 3: the lever is a flat 4.2 x 9 mm bar on the far edge of the turning handle end, the top
  run rises 22 deg, and the body's rear face is vertical (INFERENCES.md).
- The Realistic export looks flatter and greener than the render. That is the Revit viewport,
  not the material value (Faucet Finish RGB 150,145,141).
- Not modelled: brushed grain, printed hansgrohe logo, supply hoses, MEP connectors.

## Reviewer record

- 2026-10-23, the user, on the rev 1 sheets: "the thin bar handle on your model is close to the
  main faucet body. in the product photo, that lever is correctly on the far edge of the
  horizontal cylinder, so you can use it to turn the end of the cylinder. their bar handle is
  also thinner. i believe the angle at which the main vertical body bends to before bending back
  down to the faucet end, is higher than what you show. in other words, the horizontal portion of
  the upper faucet body is less parallel to the deck than what you show."
  Applied as rev 2: 6 mm bar flush with the outer end of the turning handle end (57-63 mm);
  top run 22 deg instead of 14.6 deg (INFERENCES.md). Verdict still pending.

- 2026-10-23, the user, on the rev 2 sheets: "angle looks great. make the bar handle wider and
  30 percent slimmer - its not a square. am i seeing correctly your faucet base has an angle on
  the back side? i dont see that in the product photo"
  Applied as rev 3: flat lever 4.2 x 9 mm flush at 63 mm; lower body rear face vertical at
  23.5 mm (the taper came from the drawing). Run angle kept at 22 deg. Verdict still pending.
- 2026-10-23, the user, on the rev 3 sheets: "Visual verdict: rev 3 accepted. Package it and
  upload to Drive." Rev 3 accepted.
