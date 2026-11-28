# 2300 W Cullom Avenue · BL-R37

Open [the Blender model](Cullom_BL-R37_Refined_House_Site_Garage.blend) in Blender 5.3.0. It opens on the eye-level Oakley frontage. The [Oakley render](Cullom_BL-R37_Oakley.png) shows the street approach, and the [overview](Cullom_BL-R37_Overview.png) shows the penthouse, roof terraces, house, garage and adjacent streets.

## Model scope

BL-R37 refines the November 25 SketchUp revE design study transferred in BL-R36. The work fits the entry, exterior openings and glazing, cladding returns, interior floors and helical stair. The garage study includes the slab and sill, overhead door and track, personnel landing, and stair connection from grade to the roof terrace. Site work includes continuous driveway paving, the curb and sidewalks, the retained sunken garden, and neighboring massing for street context.

The proposed garage and driveway are outside the Phase 1 scope. Elevations use the SketchUp local datum, and public-way transitions remain subject to surveyed grades and project approval. The [BL-R36 source record](../BL-R36/BL-R36.md) documents the original native transfer.

## Working in Blender

- The **Main building**, **Site**, **Garage**, and **Streets and neighbors** collections can be isolated in the Outliner. Within the house, each level separates partitions, floors, doors, glazing, millwork, and furnishings. The stair is organized by flight. **Cameras and daylight** contains the saved views and lighting.
- The scene has 632 native mesh objects with 29,072 editable base faces. The evaluated scene has 51,779 triangles. Thirteen editable Array modifiers generate 150 fence pickets. Five stair and slab pieces keep their inherited origins to preserve fitted seams at Blender's coordinate precision.
- All 154 named source paints remain available and all 26 source textures are packed. The native file audit found zero unpacked asset paths or linked libraries. The updated Blender shaders include clear and obscure glazing, wood, masonry and coated metal. A saved-file check found zero collapsed or missing UVs across 13,438 source-textured triangle sides.

## Verification

The model was saved and reopened through Blender Lab. The independent geometry audit found zero transverse crossings, same-facing overlaps, crossings continuing through seams, measurable solid penetrations, or embedded sheet witnesses. These results use a 5 µm spatial tolerance. The audit records sub-tolerance contacts, open finish surfaces, and opposing mating faces, including verified fittings on the garage personnel door. [Geometry readback](Verification/Geometry_Readback.json)

The model passed the entry and driveway surface checks, sampled headroom and width along the house stair, and the garage travel checks across 18 clearance volumes and 362 overhead-door poses. House stair headroom was at least 89.428 in across 13,842 interior-band samples, and the narrowest of 45 sampled center sections measured 36.122 in at 80 in overhead. A continuous clipping check found a 0.319 in² wall-margin projection inside the centered 36-in band at the first lower tread. The nearest point was 17.49 in from the centerline. The lowest sampled garage route headroom was 80.055 in. [Architectural readback](Verification/Architectural_Readback.md)

The [SHA-256 manifest](Verification/SHA256.txt) records the issued model, both renders, and the verification files.
