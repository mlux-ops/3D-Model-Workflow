"""Read immutable native polygon receipts and draw their actual topology.
No Blender process, scene edit, schedule change or field-survey inference.
"""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
from html import escape
import hashlib
import json
import pymupdf

ROLE = Path(__file__).resolve().parent
SOURCE = ROLE.parent / "visualization/evidence/r01"

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

inventory_path = SOURCE / "surface-plane-inventory.json"
inventory = load(inventory_path)
basis_path = ROLE / "ELEVATION_BASIS.json"
basis = load(basis_path)
result = {
    "revision": "r02a",
    "dateUtc": datetime.now(timezone.utc).isoformat(),
    "status": "READ_ONLY_RECEIPT_DERIVATION",
    "inventoryPath": str(inventory_path),
    "inventorySha256": digest(inventory_path),
    "retainedBasisPath": str(basis_path),
    "retainedBasisSha256": digest(basis_path),
    "units": {},
    "limitations": [
        "Material-slot polygons before camera/fixture/ceiling occlusion; not a visible cladding takeoff.",
        "Native polygon bounds are not measured field dimensions or verified finished-ceiling limits.",
        "No substrate, adhesive, mirror construction, finish tolerances or cut-edge assembly proved.",
        "No source scene opened, edited, saved or rendered."
    ]
}

for unit in ("North", "South"):
    checks = [x for x in inventory["powderMirrorChecks"] if x["unit"] == unit]
    assert len(checks) == 1, (unit, "unexpected plane grouping", len(checks))
    check = checks[0]
    source_path = SOURCE / f"{unit}-surface-supplement.json"
    before = digest(source_path)
    source = load(source_path)
    expected = next(x for x in inventory["inputs"] if Path(x["path"]).name == source_path.name)
    assert before == expected["sha256"], (unit, "receipt hash changed")
    assert source["status"] == "READ_ONLY_SUPPLEMENT_PASS"
    assert source["sourceSha256"] == expected["sourceBlendSha256"]
    surfaces = [x for x in source["surfaces"] if x["object"] == check["wallObject"] and x["material"] == check["wallMaterial"] and x["eligibleInActiveViewLayer"]]
    wanted = set(check["wallPolygonIndices"])
    polygons = [p for s in surfaces for p in s["polygons"] if p["index"] in wanted and p["worldNormal"][1] * check["wallNormalSignY"] > .99999]
    assert len(polygons) == len(wanted) and {p["index"] for p in polygons} == wanted
    assert all(abs(v[1] - check["wallPlaneYMetres"]) < 1e-5 for p in polygons for v in p["worldVertices"])
    after = digest(source_path)
    assert before == after, (unit, "source receipt changed during read")
    wall_bounds=check["wallBoundsMetres"]
    mirror_bounds=check["mirrorBoundsMetres"]
    left_flank=(mirror_bounds[0][0]-wall_bounds[0][0]) if unit=="North" else (wall_bounds[0][1]-mirror_bounds[0][1])
    right_flank=(wall_bounds[0][1]-mirror_bounds[0][1]) if unit=="North" else (mirror_bounds[0][0]-wall_bounds[0][0])
    projection={
        "polygonWidthMm":(wall_bounds[0][1]-wall_bounds[0][0])*1000,
        "polygonHeightMm":(wall_bounds[2][1]-wall_bounds[2][0])*1000,
        "frontViewLeftFlankMm":left_flank*1000,
        "frontViewRightFlankMm":right_flank*1000,
        "polygonAboveMirrorTopMm":(wall_bounds[2][1]-mirror_bounds[2][1])*1000,
        "qualification":"Full material-polygon projection only; visible corner and ceiling/occlusion limits unverified. Not final cuts."
    }
    result["units"][unit] = {
        "sourcePath": str(source_path), "sourceReceiptSha256": before,
        "sourceBlendSha256": source["sourceSha256"],
        "planeCheck": check, "polygons": polygons, "projectionSummary":projection,
        "retainedGeometry": basis["units"][unit]["retainedGeometry"],
        "floorPlaneZ": basis["units"][unit]["floorPlaneZ"],
        "sourceReceiptUnchanged": True
    }

(ROLE / "POWDER_FACE_EVIDENCE_R02A.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="850" viewBox="0 0 900 850">',
       '<rect width="900" height="850" fill="#faf8f3"/>']

def text(x, y, value, size=11, color="#292824", bold=False):
    weight=' font-weight="bold"' if bold else ''
    svg.append(f'<text x="{x}" y="{y}" font-family="Helvetica" font-size="{size}" fill="{color}"{weight}>{escape(value)}</text>')

text(30, 30, "POWDER WALLS | ACTUAL NATIVE POLYGON EVIDENCE", 19, bold=True)
text(30, 51, "r02a / read-only receipt derivation. No candidate tile, native scene edit or field measurement.", 12)
text(30, 71, "Grey is the actual material-slot surface before occlusion; white gaps remain empty. Retained objects are envelopes.")
text(30, 89, "The dashed former study envelope uses shelf width/mirror top. Neither outline establishes the visible ceiling.")

for index, unit in enumerate(("North", "South")):
    item = result["units"][unit]
    plane = item["planeCheck"]
    bounds = plane["wallBoundsMetres"]
    x0, x1 = bounds[0]
    z0, z1 = bounds[2]
    floor = item["floorPlaneZ"]
    left = 105 + index*430
    base_y = 660
    scale = 3.8 / .0254
    def point(v):
        x = left + ((v[0]-x0) if unit == "North" else (x1-v[0]))*scale
        y = base_y - (v[2]-floor)*scale
        return x, y
    text(left-48, 116, unit.upper() + " / " + plane["wallObject"].split("|")[-1].strip(), 14, bold=True)
    edges = Counter()
    for p in item["polygons"]:
        vertices = p["worldVertices"]
        pts = ' '.join(f'{point(v)[0]:.3f},{point(v)[1]:.3f}' for v in vertices)
        svg.append(f'<polygon points="{pts}" fill="#d7d1c5"/>')
        for a,b in zip(vertices,vertices[1:]+vertices[:1]):
            aa=(round(a[0],6),round(a[2],6))
            bb=(round(b[0],6),round(b[2],6))
            edges[tuple(sorted((aa,bb)))] += 1
    for (a,b), count in edges.items():
        if count == 1:
            pa=point([a[0],plane["wallPlaneYMetres"],a[1]])
            pb=point([b[0],plane["wallPlaneYMetres"],b[1]])
            svg.append(f'<path d="M {pa[0]:.3f} {pa[1]:.3f} L {pb[0]:.3f} {pb[1]:.3f}" stroke="#6e685d" stroke-width="1.3" fill="none"/>')
    retained=item["retainedGeometry"]
    shelf=next(v for k,v in retained.items() if "shelf" in k)
    mirror=next(v for k,v in retained.items() if "mirror" in k)
    for keyword, fill in (("mirror","#e6ebe8"),("vessel","#45413b"),("shelf","#eee4d1")):
        obj=next(v for k,v in retained.items() if keyword in k)
        b=obj["bounds"]
        a=point([b[0][0],0,b[2][0]])
        c=point([b[0][1],0,b[2][1]])
        svg.append(f'<rect x="{min(a[0],c[0]):.3f}" y="{min(a[1],c[1]):.3f}" width="{abs(c[0]-a[0]):.3f}" height="{abs(c[1]-a[1]):.3f}" fill="{fill}" stroke="#6e685d" stroke-width="1"/>')
    a=point([shelf["bounds"][0][0],0,floor])
    c=point([shelf["bounds"][0][1],0,mirror["bounds"][2][1]])
    svg.append(f'<rect x="{min(a[0],c[0]):.3f}" y="{min(a[1],c[1]):.3f}" width="{abs(c[0]-a[0]):.3f}" height="{abs(c[1]-a[1]):.3f}" fill="none" stroke="#b06d42" stroke-width="1.5" stroke-dasharray="4 3"/>')
    text(left-48, 687, f'Polygon bounds: {(x1-x0)/.0254:.3f} in wide x {(z1-z0)/.0254:.3f} in high', 11)
    text(left-48, 704, f'Plane Y {plane["wallPlaneYMetres"]:.9f} m; normal {"-Y" if plane["wallNormalSignY"]<0 else "+Y"}', 11)
    text(left-48, 721, f'Wall/mirror difference {plane["wallMinusMirrorFaceMillimetres"]:.4f} mm', 11)
    text(left-48, 738, f'{len(item["polygons"])} polygons; visible extent / ceiling still unverified', 11)

svg.append('<line x1="30" y1="760" x2="870" y2="760" stroke="#c4bcae"/>')
text(30, 782, "Readback: both native wall/mirror planes are effectively coplanar. This closes the missing South plane only.", 12)
text(30, 803, "Polygon area includes occluded wall; no visible tile quantity, ceiling datum, substrate recess or assembly is approved.")
text(30, 824, "Inputs and hashes: POWDER_FACE_EVIDENCE_R02A.json. Independent critic/technical QA/native appearance/signoff remain open.")
svg.append('</svg>')
target=ROLE / "POWDER_FACE_EVIDENCE_R02A.svg"
target.write_text('\n'.join(svg)+'\n',encoding="utf-8")
doc=pymupdf.open(target)
pix=doc[0].get_pixmap(matrix=pymupdf.Matrix(1,1),alpha=False)
pix.save(ROLE / "POWDER_FACE_EVIDENCE_R02A_review.png")
doc.close()
print(json.dumps({"status":result["status"],"unitCount":len(result["units"]),"polygonCounts":{u:len(v["polygons"]) for u,v in result["units"].items()},"sourceReceiptsUnchanged":True,"sceneOpened":False,"outputs":["POWDER_FACE_EVIDENCE_R02A.json",target.name,"POWDER_FACE_EVIDENCE_R02A_review.png"]}))
