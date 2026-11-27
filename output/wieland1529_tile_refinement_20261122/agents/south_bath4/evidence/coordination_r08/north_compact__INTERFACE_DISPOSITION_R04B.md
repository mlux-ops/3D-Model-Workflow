# North compact interface reconciliation — r04b
2026-11-22. Author reconciliation of the integrator's independent read-only survey. No scheme, source model, geometry, fixture, camera, material or schedule change. No technical or design PASS.

## Evidence and result
The complete ../visualization/INTERFACE_FINDINGS_R01.md and selected original contact records were read. The fresh North-interface-probe.json has SHA256 7430a8608ebf2d5e27ef420680da2b1e20973363f8cada0095483801802d2304 and source model SHA256 76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d, identical to the setout study's model identity.

The scoped offline script reconcile_interface_receipt_r04b.py completed successfully (session 4362, exit 0). It writes INTERFACE_RECEIPT_EXTRACT_R04B.json, INTERFACE_CONTACTS_R04B.json and CONTACT_SETOUT_RECONCILIATION_R04B.json. No Blender process was started by this role.

| Study item | New independent native evidence | Disposition |
| --- | --- | --- |
| Lower-powder unequal flanks | Inside-wall intersection widths are X-max 352.695465 mm and X-min 228.329659 mm; both agree exactly with r04a. | Keep the r04a geometry. Viewer-left is X-max when looking toward the feature wall from inside the room. These are not fabrication widths. |
| Lower-powder top limit | Sampled ceiling is Z 1.549400 m, agreeing with mirror top within about 0.00012 mm of floating-point variation. The full source host extends higher. | The 2286 mm above-counter study height is independently corroborated. Do not extend tile to the source host top; actual perimeter/edge allowance remains open. |
| Bath4 four retained contact envelopes | All four fresh worldBounds equal the four saved study envelopes at full precision. Current wall-ray hits confirm 16275500 for the head flange/water outlet and 18131310 for both return escutcheons. | The proposed B vertical and A/B horizontal field-joint strips, each explicitly 2 mm wide, intersect none of the four envelopes. This verifies one conditional setout check, not the entire tiling arrangement. |
| Bath4 overhead and base | Twenty-five room samples hit the floor underside above at approximately Z 1.616075 m and a flat floor at Z -1.524 m. | No separate ceiling, sloped shower pan, tub or drainage assembly is established. Retain the existing upper painted band and unresolved bathing arrangement. |

## Existing fixed contacts leave no proved overlay allowance
| Native part | Current support plane | Rear-most modeled offset toward room |
| --- | --- | ---: |
| Bath4 04186703 wall flange | IFC16275500, Y 23.415433884 m | Effectively 0 mm |
| Bath4 26864701 + 26843701 + 28276703 outlet backing | Same plane | Approximately 0.013 mm |
| Bath4 15757701 and 04232700 escutcheons | IFC18131310, Y 24.513984680 m | Approximately 0.420 mm |
| Lower-powder 41746340 flat wall mount | IFC18798112, Y 21.188171387 m | Effectively 0 mm |

These are signed mesh/plane offsets, not concealed backing, mortar capacity or manufacturer installation tolerances. Small existing gaps do not accommodate a new tile overlay. The design studies propose replacing the existing finish at its retained plane; the actual removal/replacement, substrate, adhesive, waterproofing, exposed edge and mount section must still be resolved. No substrate recess, fixture relocation or surface displacement is authorized by this note.

The soap mount's whole native envelope is approximately 31 x 32 mm; its rear-most vertex-set envelope is approximately 27.6 x 28.6 mm. This refines the modeled contact evidence but does not certify a physical bearing footprint. Keep Reed's true groove pitch/depth, support and edge condition on HOLD. Do not flatten a decorative patch or raise the whole field to hide the contact.

## Disposition of critic's source follow-up R04
Read ../luxury_critic/SOURCE_EVIDENCE_REVIEW_R04.md in full. Its current lower-powder A judgment remains 7.325 / REVISE. The manufacturer's [13 June 2023 Ductile article](https://livingceramics.com/it/rilievi-ductile/) was separately opened: it describes a 9 mm base and distinguishes fine concave Reed from broader convex Ribbed. It does not establish maximum finished relief gauge, measured pitch/depth or the current Elm purchase-code crosswalk. The archive fragments remain unsuitable as authenticated complete 598 x 1198 faces; relief is not derived from image luminance.

## Remaining gate
This closes the discrepancy check between the author's earlier coordinate derivation and the later independent geometry receipt. It does not close physical construction QA, actual visible finish boundaries, genuine product/profile assets, matched native before/after appearance, Deep Research disposition or prime authorization. Existing source plates, setout PDF and frozen r04 schemes remain unchanged.

## Arithmetic review and perimeter qualification
A separate peer arithmetic check of the supplied coordinate values found no material calculation or viewing-direction error. This was a check of the stated numbers and logic, not a new inspection of files, physical products or construction. The smallest calculated clearances from the checked fixture envelopes to the full 2 mm joint strips are approximately 108.4 mm horizontally and 197.6 mm for B's vertical joints. These are geometric envelope clearances, not manufacturer drilling or bearing dimensions.

The powder's 1141.999977 mm equal-course height is a raw value. If top and bottom perimeter allowances are a_top and a_bottom in millimetres, maintaining equal cut heights requires:

    cut_height_mm = (2285.999954 - 2 - a_top - a_bottom) / 2
    joint_center_Z_m = 0.406399995 + (a_bottom - a_top) / 2000

Unequal allowances move the joint center; keeping the original center instead would require unequal cut heights. Final selection of that datum and actual movement allowances remains open. Each flank width also needs its own corner/mirror allowance. Reed's 16.974876 mm and Topo's 37.949753 mm remaining stock widths must cover all applicable kerfs and outer trimming; gross height spares are 56.000023 mm and 58.000023 mm respectively. The one-Topo-stock rectangle nesting proves neither authentic print scale nor continuity between courses. No fabrication quantity or gate advancement follows from this arithmetic check.
