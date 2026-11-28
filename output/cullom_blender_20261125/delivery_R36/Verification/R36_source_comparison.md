# 2300 W Cullom · SketchUp rev E compared with BL-R32 and BL-R35

The model view for the main building, site and garage follows the saved SketchUp rev E composition and its local axes. The November 25 schematic drawings describe a smaller Phase 1 house and put the garage in Phase 2. The imported garage documents the source design. It carries no Phase 1 area or selection decision.

## Source and baseline

The 12,348,933-byte rev E source has SHA-256 `BD3D8F22A37B9AA77AAA75B66EEE76BE2891B7A5E6D067798DFF2CF2B77BB91D`. SketchUp 27.0.277's native API read the byte-identical working copy and reported file version 24.0.594 and model GUID `366086e7-a1df-409d-8aa8-8a624e9a3a48`.

BL-R32 contains an earlier imported SketchUp branch, derived from the separate ID-set file, and a drawing-based Phase 1 branch. The R36 element CSV compares the source against the former by persistent ID. The drawing controls JSON traces 58 checks against the latter in both R32 and R35, including measured frame extents for 31 window groups. Cross-file matches use source object IDs only where both files retain them.

## Element comparison

The CSV contains 2,108 paths, including the model root. A row's R36 source path identifies the corresponding SketchUp occurrence. R32-only rows identify historical elements. Bounds and distances are in inches from each model's local origin, X north and Y west. Shared geometry was compared on the expanded occurrence's direct mesh vertices after applying its complete parent transform. Each reported maximum is the larger of the two directed nearest-vertex distances.

| Direct geometry comparison | Paths |
|---|---:|
| Vertex sets agree within 1/64 in | 1,438 |
| Vertex sets differ by more than 1/64 in | 51 |
| Shared occurrence with no direct surface in either file | 39 |
| Rev E only | 15 |
| R32 legacy branch only | 565 |

The comparison found 415 changes in occurrence visibility. Of 104,016 face occurrences sharing an ID, two differed in their effective front material name. The vertex test measures positions. Triangle counts, native face-ID overlap and front-material changes appear in separate CSV columns. It does not establish identical texture mapping or topology.

## Design differences to retain for coordination

| Element | SketchUp rev E geometry | Phase 1 drawing and inherited Blender evidence |
|---|---|---|
| Main building | The cedar and bronze exterior assembly is under `6098103`. Its south body, east base, plinths and several frame components differ from R32's earlier imported branch. Interior slab groups `6098101/6097343` and `6098101/6097344` also differ. | The Nov 25 PDF cover and A-102 give a 25 ft 7 in × 46 ft 4 in body with a 3 ft bay. The Phase 1 CAD-profile wall assemblies are separate geometry. |
| Floor elevations | The direct mesh tops are 68.16 in on slab group `6098101/6097343` and 320.16 in on roof slab group `6098101/6097352`. The concrete basement slab `6098099/6095695/5986950` tops at −57.8 in. | The drawings put the 1F datum at 64 in, roof sheathing at 316 in at the eaves and the LL slab at −62 in. The three cited rev E mesh tops are approximately 4.2 in higher. Slab extremities alone do not establish a finished walking surface. |
| Roof doghouse | Four named penthouse wall groups ending in `6095723` through `6095726` span 188.04 × 150.48 in together. The separate named skylight tops at 476.16 in. | Nov 25 PDF p. 1 selects 185.375 × 153.75 in. R32 and R35 wall extents are 185.441 × 153.835 in. A-104 also contains an H9 target of 193.5 × 148.25 in. Source wall extents and the drawing selections are distinct. |
| Stairs, landing and opening | The three rev E horseshoe flights under `6934208` each carry the source description “15 equal treads.” Its upper flight is `6934208/6949767`. The powder-room door at `6235313/6255695` is a source-named flush door. | A-104 requests 17 upper treads and 18 risers. R33 added a terminal step and R35 retained it. A-102 locates a north powder pocket door and documents a 36 in rear landing against a 40 in stair. |
| Glazing and partitions | Rev E contains window geometry under the cedar and bronze assembly, plus Revit-derived window and wall instances. Partition `6098099/6095696/5987077` changes by a maximum nearest-vertex distance of 20.62 in. Two other partitions under the same parent have rev-E-only paths. | The window controls include measured R32/R35 outer-jamb spans and drawing opening dimensions. For W113 the measured jamb span is 34.081 in and the cited opening width is 49.5 in. These measure different building elements. |
| Site | Context parents `5608203` and `5731942` share all 252 unique visible face vertex sets. Six faces on the neighbor at X 90–112 ft, Y 4–28 ft change from brick to white. The initial view uses the white variant under `5731942`. The site/roof study appears under `6098100`. | The PDF gives a 32 ft 0¾ in × 86 ft subject parcel. G0.4 identifies neighboring 4310 N Oakley as a separate parcel. The context's modeling coordinates carry no surveyed geodetic tie. |
| Garage | The native `GARAGE TOP` deck at `6098099/6095701/5986975` measures 228 × 220 in across its top-view bounds. Rev E includes a named 16 × 7 ft overhead door at `6098099/6095697/5987034`. The door group contains geometry beyond the nominal panel. | Phase 1 omits the garage. The R34/R35 alternatives remain separate. The deck extents describe a source component and cannot establish the entire garage footprint or an option selection. |
| Fixtures and mechanical | The source contains hidden Revit-derived fixture families, including two washer instances at `6098099/6095695/5986966` and `6098099/6095695/5986969`. Their geometry and visibility have independent source IDs. | The drawing controls identify visible design intent for LL laundry and bath, the 2F shower and WH-1 in the roof doghouse. R35 chase envelopes and drainage markers retain their coordination status. |
