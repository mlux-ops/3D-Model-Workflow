# Native SketchUp to Blender transfer

Read an exact SKP file using the locally installed SketchUp desktop C API. The extractor writes source-coordinate geometry, a placement inventory and native Classic materials. The companion importer creates editable Blender meshes from that export.

## Export a model

Use 64-bit Windows Python 3.11 or later with NumPy and a local SketchUp installation. The extractor discovers registered SketchUp desktop installations and selects the highest executable product version. Use `--sketchup-dir` to select a particular installation. The verified runtime was SketchUp 27.0.277 with C API 15.0.

Run from the folder containing these scripts. Supply an existing SKP and a new output directory. For a release source, add `--expected-sha256` followed by its known 64-character digest.

```powershell
python .\skp_extract.py 'D:\Job\Design.skp' 'D:\Job\Exports\Design_R01'
```

The command opens the SKP for reading, checks its SHA-256 before and after extraction, validates native array counts and PNGs, and stages the export before publishing the new directory. Existing output directories cause an error. A nonzero exit identifies an unsuccessful transfer.

## Import in Blender

Open a fresh Blender file or a working copy of the target file. Run the following in Blender's Python console, adjusting the two directory paths. The importer adds editable objects to the supplied collection on each invocation.

```python
import bpy, sys
from pathlib import Path
sys.path.insert(0, r"D:\Tools\SketchUpTransfer")
from blender_import import import_source
export = Path(r"D:\Job\Exports\Design_R01")
result = import_source(export / "geometry.json.gz", export / "materials" / "materials.json", bpy.context.scene.collection)
```

The default placement uses SketchUp's model origin and converts inches to metres. To register against an existing Blender project, pass a measured Blender `mathutils.Matrix` with the `root_matrix` keyword. Native imports and any intentional project-level exclusions can be reviewed in a working copy before saving a successor.

## Export contents

| File | Contents |
| --- | --- |
| `geometry.json.gz` | Native triangulation, normals, front/back UVs and material names, loose edges, persistent IDs, native definition groups, component instances, transforms, tags and visibility. Lengths are inches, Z is up and matrices are column-major. Unpainted faces inherit instance paint. Apply the material's S/T scales to inherited texture coordinates only. |
| `occurrences.json` | Every placed instance by persistent-ID path, its cumulative visibility, direct face count and model-space bounding box. Bounds enclose the transformed definition box and can be conservative for rotated components. |
| `materials/materials.json` and PNGs | Native Classic materials keyed by persistent ID, exact material names, front/back defaults, sRGB colors, opacity, colorized textures, PNG dimensions, scale factors and digest. |
| `extraction_summary.json` | Input path, byte count, SHA-256, model GUID and saved version, executable product version, C API version, time, geometry/material counts and SHA-256 of the exported data files. |

## Supported scope

The extractor follows placed definitions from the model root, including group and component instances hidden by entity, layer or parent. Native triangulation includes face openings. Loose curve geometry is represented by its native edge segments. Original n-gon topology, parametric curve definitions, edge display styling, scenes, camera paths, active section cuts, dynamic-component behaviors, extension data and survey registration are outside this mesh transfer. The summary counts guide lines, guide points, dimensions, text and section planes.

Standalone images, 3D polylines, native lights in runtimes that expose lights, non-affine face UVs, and PBR materials cause an explicit error. The reader also fails on newer/partial native loads, missing material references, invalid texture images and incomplete mesh arrays. Third-party rendering properties are outside the Classic material schema. Verify geometry, textures and source-specific alternatives in the intended Blender view.

## Repeatability

Compare two exports of the same model with the command below. It compares every geometry and placement field, the complete material registry, and each texture filename and byte. It excludes the top-level extraction metadata and gzip container metadata from geometry and placement comparisons. Exit code zero means all compared contents match.

```powershell
python .\compare_exports.py 'D:\Job\Exports\Reference' 'D:\Job\Exports\Candidate'
```
