"""Copy-only 1448 North Wells facade refinement, exported in local metres.

The historical NDF mesh and its existing six material slot semantics remain
unchanged; architectural trim is added to the public street elevation only.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

import numpy as np
import trimesh


HERE = Path(__file__).resolve().parent
SOURCE = Path("E:/Wieland1529_site_data/phase20/nearby_detail/meshes_facade/NDF_785641.json")
RECEIPT = SOURCE.with_suffix(".record.json")
OUTPUT = HERE / "NDF_785641_1448_Wells_FireplaceInn_Facade_Copy_R01.glb"
SLOT_NAMES = ["00_Wall", "01_Roof", "02_Metal", "03_Glass", "04_Frame", "05_Trim"]
SLOT_COLORS = [(145, 92, 70, 255), (82, 80, 77, 255), (54, 57, 61, 255), (45, 71, 84, 255), (36, 39, 43, 255), (155, 153, 146, 255)]


def mesh(vertices, faces, material_name: str, rgba: tuple[int, int, int, int]) -> trimesh.Trimesh:
    result = trimesh.Trimesh(vertices=np.asarray(vertices, dtype=np.float64), faces=np.asarray(faces, dtype=np.int64), process=False)
    result.visual.material = trimesh.visual.material.PBRMaterial(name=material_name, baseColorFactor=rgba, metallicFactor=0.0, roughnessFactor=0.75)
    return result


def rect(vertices: list, faces: list, corners: list, flip: bool=False) -> None:
    index=len(vertices)
    vertices.extend(corners)
    if flip:
        faces.extend([[index,index+2,index+1],[index,index+3,index+2]])
    else:
        faces.extend([[index,index+1,index+2],[index,index+2,index+3]])


def main() -> None:
    src = json.loads(SOURCE.read_text(encoding="utf-8"))
    record = json.loads(RECEIPT.read_text(encoding="utf-8"))
    points=np.asarray(src["vertices"],float)
    tri=np.asarray(src["triangles"],int)
    slots=np.asarray(src["tri_mat"],int)
    print("SOURCE", len(points),len(tri),"PIVOT",src["pivot"])
    print("BOUNDS cm",points.min(axis=0).round(2).tolist(),points.max(axis=0).round(2).tolist())
    print("TRI SLOTS",dict(Counter(slots)))
    print("REC",{k:record[k] for k in ("source_triangles","triangles","storeys","measured_top_cm")})
    pieces = {k: [] for k in range(6)}
    # Source actor local units are centimetres; GLB vertices are metres.
    for k in range(6):
        ix = np.flatnonzero(slots == k)
        if len(ix):
            original = trimesh.Trimesh(vertices=points / 100.0, faces=tri[ix], process=False)
            pieces[k].append(original)

    # The measured 1448 Wells street wall is the WEST SIDE Wells frontage at
    # local y~-1930 cm, x=-408..328 cm; the existing street-facing roof tier
    # ends z~579 cm. Leave rear/taller roof tier, sidewalls and pivot untouched.
    # The undated source image also happens to contain 1500 Wells; its LEFT
    # photographed building is 1448 Fireplace Inn. It supports dark cladding,
    # upper divided glazing and a glazed restaurant entrance. Overall counts,
    # separations, and fine trim are visual interpretations.
    def add_box(k: int, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float):
        x0,x1=sorted((x0,x1));y0,y1=sorted((y0,y1));z0,z1=sorted((z0,z1))
        if not (x1 > x0 and y1 > y0 and z1 > z0):
            raise ValueError("invalid positive box")
        solid = trimesh.creation.box(extents=((x1-x0)/100, (y1-y0)/100, (z1-z0)/100))
        solid.apply_translation(((x0+x1)/200, (y0+y1)/200, (z0+z1)/200))
        pieces[k].append(solid)

    # Source-faithful major two-storey geometry is untouched. A thin dark
    # metal storefront skin covers the formerly generic repetitive windows.
    # Real glazing is an independent recessed plane, surrounded by black
    # framing with actual depth, avoiding photographic or painted impostors.
    left, right = -368.0, 288.0
    ywall = -1930.0
    skin_back, skin_front = -1959.0, -1963.0
    add_box(2, left, right, skin_back, skin_front, 7, 535)
    # Flat molded top/parapet liner below the existing measured 579cm roof.
    add_box(5, left-18, right+18, -1990, -1959, 531, 553)
    add_box(2, left-20, right+20, -1965, -1944, 553, 564)
    # Upper floor continuous steel storefront: four large industrial glazing
    # panels, robust mullions and transom, strong dark metal sill and head.
    x_div = [-344, -185, -26, 133, 266]
    add_box(2, left, right, -2000, -1956, 302, 325)
    add_box(2, left, right, -1990, -1956, 508, 530)
    for lo, hi in zip(x_div[:-1], x_div[1:]):
        add_box(3, lo+8, hi-8, -1989, -1982, 340, 501)
        add_box(4, lo+8, hi-8, -2004, -1987, 331, 343)
        add_box(4, lo+8, hi-8, -2004, -1987, 498, 509)
        add_box(4, lo+8, lo+20, -2004, -1987, 343, 498)
        add_box(4, hi-20, hi-8, -2004, -1987, 343, 498)
        add_box(4, lo+20, hi-20, -2006, -1988, 413, 423)
    # Ground floor: expansive restaurant glazing and a legible central glazed
    # double-leaf entry with a stronger surrounding metal portal.
    add_box(2, left, right, -1995, -1957, 251, 294)
    add_box(2, left-8, left+8, -1982, -1951, 10, 530)
    add_box(2, right-8, right+8, -1982, -1951, 10, 530)
    add_box(5, left, right, -2011, -1984, 11, 28)
    for lo, hi in [(-337,-168), (70,261)]:
        add_box(3,lo,hi,-1989,-1982,52,239)
        add_box(4,lo-6,lo+7,-2006,-1981,41,251)
        add_box(4,hi-7,hi+6,-2006,-1981,41,251)
        add_box(4,lo,hi,-2006,-1981,239,252)
        add_box(4,lo,hi,-2006,-1981,42,55)
        add_box(4,lo,hi,-2007,-1982,126,134)
    # Two glazed front entry leaves and deep central jambs.
    add_box(3,-127,-25,-1988,-1981,39,235)
    add_box(3,-23,79,-1988,-1981,39,235)
    for x in [-139,-127,-25,-23,79,91]:
        add_box(4,x,x+8,-2006,-1980,29,245)
    add_box(4,-143,94,-2005,-1981,235,249)
    add_box(4,-143,94,-2005,-1981,27,42)
    add_box(2,-156,106,-2029,-1985,247,272)
    # Shallow rectangular canopy/continuous dark sill beneath a quiet fascia.
    add_box(2,left-4,right+4,-2053,-1974,274,285)
    add_box(2,left-4,right+4,-2047,-1974,286,296)
    for x in (-300,214):
        add_box(2,x,x+16,-2037,-1973,263,276)
    # Dark upper pilasters and side coursing; six existing native material
    # semantics are retained without adding new texture dependencies.
    for x in (-368,-355,275,288):
        add_box(2,x,x+8,-1990,-1952,308,536)

    scene = trimesh.Scene()
    for k in range(6):
        if not pieces[k]:
            continue
        joined = trimesh.util.concatenate(pieces[k])
        rgba = SLOT_COLORS[k]
        joined.visual = trimesh.visual.TextureVisuals(
            uv=np.zeros((len(joined.vertices),2)),
            material=trimesh.visual.material.PBRMaterial(
                name=SLOT_NAMES[k], baseColorFactor=rgba,
                metallicFactor=0.45 if k in (2,4) else 0.0,
                roughnessFactor=0.24 if k == 3 else 0.66
            )
        )
        scene.add_geometry(joined, geom_name=SLOT_NAMES[k], node_name=SLOT_NAMES[k])
    OUTPUT.write_bytes(trimesh.exchange.gltf.export_glb(scene))
    print("GLB", OUTPUT, "bytes", OUTPUT.stat().st_size)
    print("MATERIAL ORDER", SLOT_NAMES)
    print("GEOMETRY", sum(len(v.faces) for v in pieces[0]), "wall source faces retained")


if __name__ == "__main__":
    main()
