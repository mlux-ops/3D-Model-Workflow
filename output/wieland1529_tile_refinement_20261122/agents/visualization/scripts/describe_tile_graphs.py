"""Summarize retained native JSON, never launch or modify Blender."""
from pathlib import Path
from collections import Counter
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
unit = sys.argv[1]
mode = sys.argv[2] if len(sys.argv) > 2 else "summary"
needle = sys.argv[3] if len(sys.argv) > 3 else ""
data = json.loads((ROOT / "evidence/r01" / f"{unit}-native-baseline.json").read_text(encoding="utf-8"))
if mode == "summary":
    unknown = Counter((a["name"], a["type"]) for mesh in data["geometry"].values() for a in mesh["attributes"] if a.get("unhashedType"))
    print(json.dumps({"unit": unit, "unknownAttributes": [[*key, value] for key, value in unknown.items()],
                      "scene": {key: data["scene"][key] for key in ("name", "frame", "camera", "units", "view", "display", "libraries")}}, ensure_ascii=False))
    for material in data["tileMaterials"]:
        print(json.dumps({"material": material["name"], "properties": material["properties"],
                          "nodeCount": len(material["graph"]["nodes"]),
                          "images": sorted({node["image"] for node in material["graph"]["nodes"] if node["image"]}),
                          "users": [{"object": user["object"], "type": user["type"], "slots": user["slots"]} for user in material["objectUsers"]]}, ensure_ascii=False))
elif mode == "masks":
    for material in data["tileMaterials"]:
        if needle not in material["name"]:
            continue
        graph = material["graph"]
        nodes = {node["name"]: node for node in graph["nodes"]}
        inputs = {(link[2], link[3]): link[:2] for link in graph["links"]}
        def expr(name, socket, depth=0):
            if depth > 40:
                return ["DEPTH_LIMIT", name, socket]
            node = nodes[name]
            def get(identifier, value=None):
                link = inputs.get((name, identifier))
                return expr(*link, depth+1) if link else value
            if node["type"] == "ShaderNodeMath":
                return [node["attrs"].get("operation"), *[get(k,v) for k,v in node["inputs"]]]
            if node["type"] == "ShaderNodeSeparateXYZ":
                return [socket, get("Vector")]
            if node["type"] in ("ShaderNodeTexCoord", "ShaderNodeNewGeometry"):
                return [node["type"], socket]
            return [node["type"], name, socket]
        print(json.dumps({"material": material["name"], "properties": material["properties"]}, ensure_ascii=False))
        for node in graph["nodes"]:
            if node["type"] == "ShaderNodeMixShader":
                fac = inputs.get((node["name"], "Fac"))
                print(json.dumps({"mix": node["name"], "label": node["label"], "factor": expr(*fac) if fac else dict(node["inputs"]).get("Fac"),
                                  "shaderInputs": [link for link in graph["links"] if link[2] == node["name"] and link[3] != "Fac"]}, ensure_ascii=False))
            elif node["type"] == "ShaderNodeMath" and node["attrs"].get("operation") == "DIVIDE":
                print(json.dumps({"divide": node["name"], "expression": expr(node["name"], "Value")}, ensure_ascii=False))
elif mode == "graph":
    for material in data["tileMaterials"]:
        if needle not in material["name"]:
            continue
        graph = material["graph"]
        inputs = {(link[2], link[3]): link[:2] for link in graph["links"]}
        print(json.dumps({"material": material["name"], "properties": material["properties"]}, ensure_ascii=False))
        for node in graph["nodes"]:
            if node["type"] in ("ShaderNodeMath", "ShaderNodeMixShader", "ShaderNodeMixRGB", "ShaderNodeMix", "ShaderNodeSeparateXYZ", "ShaderNodeTexCoord", "ShaderNodeNewGeometry", "ShaderNodeVectorMath", "ShaderNodeMapping", "ShaderNodeTexImage", "ShaderNodeBsdfPrincipled", "ShaderNodeOutputMaterial"):
                print(json.dumps({"node": node["name"], "type": node["type"], "label": node["label"], "attrs": node["attrs"], "image": node["image"],
                                  "inputs": [[name, {"linkedFrom": inputs[(node["name"], name)]} if (node["name"], name) in inputs else value] for name, value in node["inputs"]],
                                  "otherLinks": [link for link in graph["links"] if link[2] == node["name"] and link[3] not in [value[0] for value in node["inputs"]]]}, ensure_ascii=False))
else:
    raise ValueError("Mode must be summary, masks or graph")
