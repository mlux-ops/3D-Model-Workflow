# Camera and lighting parity — 28 selected r01 views

2026-11-22 · preparatory manifest, no model loaded/saved/rendered.

All camera positions and lenses match the retained render receipts within 0.01 mm/0.00001 mm respectively. All six framing-r02 overrides are included. Full manual camera matrices use the original look-at algorithm and Blender 5.3 RNA defaults. Existing-camera matrices/DOF are from fresh r01 native snapshots. This reconstructs settings; actual comparison rendering is pending.

| Unit | View | Camera | Lens mm | r02 override | Fill |
| --- | --- | --- | ---: | --- | --- |
| North | Primary-shower | Continuation review camera | 12.000 | yes | 10 W / 0.36 m disk |
| North | Bath-2-shower | Continuation review camera | 16.800 | no | 10 W / 0.36 m disk |
| North | Bath-3-shower | Continuation review camera | 16.200 | no | 10 W / 0.36 m disk |
| North | Bath-4-shower | Continuation review camera | 13.900 | no | 10 W / 0.36 m disk |
| North | Primary-vanity | Interior still  /  Primary Bath | 19.000 | no | off |
| North | Bath-2-vanity | Continuation review camera | 26.000 | yes | 10 W / 0.36 m disk |
| North | Bath-3-vanity | Continuation review camera | 28.000 | yes | 10 W / 0.36 m disk |
| North | Bath-4-overview | Interior still  /  Lower Full Bath | 19.000 | no | off |
| North | Powder-vanity | Interior still  /  Main Powder | 19.000 | no | off |
| North | Powder-2-vanity | Interior still  /  Lower Powder | 19.000 | no | off |
| North | Primary-freestanding-filler | Continuation review camera | 26.000 | no | 10 W / 0.36 m disk |
| North | Powder-faucet-detail | Continuation review camera | 37.000 | no | 10 W / 0.36 m disk |
| North | Correction-north-0-0 | Continuation review camera | 30.000 | no | 10 W / 0.36 m disk |
| North | Correction-north-0-1 | Continuation review camera | 27.000 | yes | 10 W / 0.36 m disk |
| North | Correction-north-2-23 | Continuation review camera | 30.000 | no | 10 W / 0.36 m disk |
| North | Correction-north-5-33 | Continuation review camera | 30.000 | no | 10 W / 0.36 m disk |
| South | Primary-shower | Continuation review camera | 16.300 | no | 10 W / 0.36 m disk |
| South | Bath-2-shower | Continuation review camera | 15.700 | no | 10 W / 0.36 m disk |
| South | Bath-3-shower | Continuation review camera | 16.200 | no | 10 W / 0.36 m disk |
| South | Bath-4-shower | Continuation review camera | 14.800 | no | 10 W / 0.36 m disk |
| South | Primary-vanity | Interior still  /  Primary Bath | 19.000 | no | off |
| South | Bath-2-vanity | Continuation review camera | 26.000 | yes | 10 W / 0.36 m disk |
| South | Bath-3-vanity | Continuation review camera | 28.000 | yes | 10 W / 0.36 m disk |
| South | Bath-4-vanity | Interior still  /  Bedroom 4 Bath | 19.000 | no | off |
| South | Powder-vanity | Interior still  /  Powder Vanity | 19.000 | no | off |
| South | Bath-4-faucet-detail | Continuation review camera | 38.000 | no | 10 W / 0.36 m disk |
| South | Powder-faucet-detail | Continuation review camera | 37.000 | no | 10 W / 0.36 m disk |
| South | Correction-south-3-24 | Continuation review camera | 30.000 | no | 10 W / 0.36 m disk |

Baseline/A/B must use the same view manifest, scene light/world hashes, color management, visibility, render settings and seed. Original 12-second/32-sample images remain contextual references. Fixed comparisons will use identical controlled settings recorded in the JSON; no candidate-only exposure or fill changes.

Source native scenes retain 141 North and 98 South lights. Their full settings and object transforms are retained in the native audit; world/light/collection hashes are carried in the manifest. The camera-only factory process created no native model derivative.
