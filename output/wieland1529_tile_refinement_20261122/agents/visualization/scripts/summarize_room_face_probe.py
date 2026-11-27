"""Bounded summaries of immutable room probes; no native model access or writes."""
from pathlib import Path
from collections import defaultdict
import argparse
import json

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("unit", choices=("North", "South"))
parser.add_argument("--room")
parser.add_argument("--object")
parser.add_argument("--statics", action="store_true")
parser.add_argument("--axis", choices=("X", "Y", "Z"))
parser.add_argument("--coordinate", type=float)
args = parser.parse_args()
report = json.loads((ROOT / "evidence/r01" / f"{args.unit}-room-face-probe.json").read_text(encoding="utf-8"))


def bounds(points):
    return [[round(min(v[k] for v in points), 9), round(max(v[k] for v in points), 9)] for k in range(3)]


if not args.object and not args.statics:
    for view in report["wallSightlines"]:
        samples = view.get("samples", [])
        center = next((sample["hit"] for sample in samples if sample["normalizedFrameSample"] == [0, 0]), None)
        groups = defaultdict(list)
        for sample in samples:
            hit = sample["hit"]
            if hit:
                key = (hit["object"], hit["materialSlot"], hit["material"], tuple(round(v, 5) for v in hit["worldNormal"]))
                groups[key].append(hit)
        summary = [{"object": key[0], "slot": key[1], "material": key[2], "normal": key[3],
                    "sampleHits": len(hits), "hitBounds": bounds([h["point"] for h in hits]),
                    "polygonIndices": sorted({h["polygonIndex"] for h in hits})} for key, hits in groups.items()]
        print(json.dumps({"view": view["view"], "center": center, "wallHitGroups": summary}, ensure_ascii=False))

for room in report["rooms"]:
    if args.room and args.room != room["name"]:
        continue
    if args.statics:
        print(json.dumps({"room": room["name"], "statics": room["freshNamedStaticObjects"]}, ensure_ascii=False))
    if not args.object:
        continue
    for wall in room["surfaces"]:
        if args.object not in wall["object"]:
            continue
        groups = defaultdict(list)
        for polygon in wall["polygons"]:
            normal = polygon["worldNormal"]
            axis = max(range(3), key=lambda k: abs(normal[k]))
            verts = polygon["worldVertices"]
            spread = max(v[axis] for v in verts)-min(v[axis] for v in verts)
            plane = round(sum(v[axis] for v in verts)/len(verts), 6)
            key = (polygon["materialSlot"], polygon["material"], tuple(round(v, 5) for v in normal), "XYZ"[axis] if spread < 1e-5 else "non-axis", plane)
            groups[key].append(polygon)
        summary = [{"slot": key[0], "material": key[1], "normal": key[2], "axis": key[3], "plane": key[4],
                    "polygonIndices": [p["index"] for p in polygons],
                    "originalFaceBounds": bounds([v for p in polygons for v in p["worldVertices"]]),
                    "planningEnvelopeClippedBounds": bounds([v for p in polygons for v in p["searchClippedVertices"]])} for key, polygons in groups.items()
                   if (not args.axis or key[3] == args.axis) and (args.coordinate is None or abs(key[4]-args.coordinate) < .00002)]
        print(json.dumps({"room": room["name"], "object": wall["object"], "groups": summary}, ensure_ascii=False))
