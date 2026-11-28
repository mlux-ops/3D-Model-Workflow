# 2300 W Cullom Avenue · BL-R36

The Blender file opens on **R36 | Main building, site and garage**. The three subject collections can be selected or hidden independently. The garage collection includes the wall shell, overhead and personnel doors, access stair, slab, guard and roof deck. The opening camera looks toward the Oakley frontage. Two additional cameras show the garage approach and the main entry.

## Source and scope

The geometry and appearance in this scene come from the November 25 SketchUp revE file. The project’s SketchUp folder lists this as its latest model. Its local copy matched the registered source size of 12,348,933 bytes and SHA-256 `bd3d8f22a37b9aa77aaa75b66eee76be2891b7a5e6d067798dff2cf2b77bb91d`. The reader used the SketchUp 2027 native API, version 27.0.277, on a byte-identical working copy. The source file reports version 24.0.594. [SketchUp source on Drive](https://drive.google.com/file/d/18T1fVA_Gm8QBz-nsmTxuec_xBhip1nqm/view)

The house and garage depict the SketchUp design study. The November 25 Phase 1 schematic describes a smaller house, with garage alternatives carried in Phase 2. The scene selector retains the 46 earlier presentation and coordination scenes. The source comparison in the Verification folder identifies differences in the floor elevations, penthouse, stair geometry, glazing and garage.

## Working in the model

- **Geometry.** Each occurrence retains its native parent, position and persistent path in the object property `skp_path`. Source face IDs are stored on the editable triangle meshes. Coordinates retain the original local origin and axes, with one SketchUp inch equal to 0.0254 metres.
- **Materials.** The file contains 154 source paints, including front and back assignments, inherited paint, opacity and side-specific UVs. All 26 extracted source texture images are embedded. The original classic paints use a neutral Blender roughness where the source provides no physical roughness value.
- **View layers.** **Model** shows a single copy of the streets and neighbors. Both enabled SketchUp neighborhood branches occupy identical positions, with six polygons on the north neighbor painted differently. The default view uses the white-painted version. **SketchUp visibility** restores the brick alternative together with the library-wall study and scale figure.

## Verification

The saved file was reopened in Blender 5.3.0 through the Blender Lab integration and checked independently against the native source. All 155,983 placed triangles, 78 loose edges, both sides’ material mappings and all 26 packed texture images passed. The maximum checked vertex deviation was 0.0032 mm. The 46 inherited scenes and their 6,454 objects and 3,761 meshes also matched BL-R35.

The Verification folder contains the file and source hashes, Blender Lab readback, source-to-Blender verification results, a 2,108-path comparison with BL-R32, and 58 Phase 1 drawing controls.

## Repeat the transfer

`SketchUp_Blender_native_transfer.zip` contains the read-only SketchUp extractor, Blender importer and usage guide. A second extraction through this reusable tool reproduced the geometry, occurrence inventory, material registry and all 26 PNGs. The verified native export is included in `Verification/SketchUp_revE_native.zip` for comparison with a future revision.
