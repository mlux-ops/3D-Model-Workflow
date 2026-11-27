"""Extract exact shader-layer conditions and physical modules from saved read-only audits."""
from pathlib import Path
from itertools import product
import json
import hashlib

ROOT = Path(__file__).resolve().parents[1]

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()

class Graph:
    def __init__(self, material):
        self.material = material
        self.nodes = {node["name"]:node for node in material["graph"]["nodes"]}
        self.incoming = {(link[2],link[3]):link[:2] for link in material["graph"]["links"]}
        self.ext = {node["name"]:node["settings"] for node in material["extendedNodeSettings"]}

    def input_expr(self, name, socket, default=None):
        link = self.incoming.get((name,socket))
        if link:
            return self.expr(*link)
        return dict(self.nodes[name]["inputs"]).get(socket,default)

    def expr(self,name,socket,depth=0):
        if depth > 60:
            raise ValueError("Cyclic/oversized expression")
        node = self.nodes[name]
        if node["type"] == "ShaderNodeMath":
            operation = node["attrs"]["operation"]
            arity = 1 if operation in ("ABSOLUTE","FLOOR","CEIL","FRACT","SQRT","SIGN","SINE","COSINE","ROUND","TRUNC") else 3 if operation in ("MULTIPLY_ADD","COMPARE","SMOOTH_MIN","SMOOTH_MAX","WRAP") else 2
            args = []
            for key,value in node["inputs"][:arity]:
                link = self.incoming.get((name,key))
                args.append(self.expr(*link,depth+1) if link else value)
            return {"op":operation,"args":args,"node":name,"clamp":self.ext.get(name,{}).get("use_clamp",False)}
        if node["type"] == "ShaderNodeSeparateXYZ":
            source = self.incoming.get((name,"Vector"))
            if source and self.nodes[source[0]]["type"] == "ShaderNodeNewGeometry":
                return {"axis":socket,"source":source[1]}
            return {"axis":socket,"sourceExpression":self.expr(*source,depth+1) if source else None}
        if node["type"] in ("ShaderNodeNewGeometry","ShaderNodeTexCoord"):
            return {"source":node["type"],"output":socket}
        return {"unresolvedNode":name,"type":node["type"],"output":socket}

    def ancestors(self,name,seen=None):
        seen = set() if seen is None else seen
        if name in seen:
            return seen
        seen.add(name)
        for (target,_),source in self.incoming.items():
            if target == name:
                self.ancestors(source[0],seen)
        return seen

    def color_images(self,name):
        source = self.incoming.get((name,"Base Color"))
        ancestor = self.ancestors(source[0]) if source else set()
        return sorted({self.nodes[n]["image"] for n in ancestor if self.nodes[n]["image"]})

    def modules(self,name):
        result = []
        for n in sorted(self.ancestors(name)):
            node = self.nodes[n]
            if node["type"] != "ShaderNodeMath" or node["attrs"].get("operation") != "DIVIDE":
                continue
            expression = self.expr(n,"Value")
            numerator,denominator = expression["args"][:2]
            if not isinstance(denominator,(int,float)):
                continue
            origin = 0.0
            coordinate = numerator
            if isinstance(numerator,dict) and numerator.get("op") == "SUBTRACT":
                coordinate,origin = numerator["args"][:2]
            if isinstance(coordinate,dict) and coordinate.get("source") == "Position" and isinstance(origin,(int,float)):
                result.append({"node":n,"worldAxis":coordinate["axis"],"moduleM":denominator,"originM":origin})
        return result

    def leaves(self):
        outputs = [node for node in self.nodes.values() if node["type"] == "ShaderNodeOutputMaterial"]
        active = [node for node in outputs if self.ext.get(node["name"],{}).get("is_active_output")]
        outputs = active or outputs
        assert len(outputs) == 1,(self.material["name"],"Ambiguous output")
        surface = self.incoming.get((outputs[0]["name"],"Surface"))
        assert surface,(self.material["name"],"No connected surface")
        rows = []
        def walk(name,conditions):
            node = self.nodes[name]
            if node["type"] == "ShaderNodeMixShader":
                factor = self.input_expr(name,"Fac",0.5)
                for socket,value in (("Shader",0),("Shader_001",1)):
                    link = self.incoming.get((name,socket))
                    assert link,(name,socket,"Missing branch")
                    walk(link[0],conditions+[{"mix":name,"selectedFactor":value,"expression":factor}])
            else:
                ancestors = self.ancestors(name)
                rows.append({"shader":name,"type":node["type"],"conditions":conditions,
                             "albedoImages":self.color_images(name),
                             "allUpstreamImages":sorted({self.nodes[n]["image"] for n in ancestors if self.nodes[n]["image"]}),
                             "coordinateModules":self.modules(name),
                             "shaderInputs":node["inputs"],
                             "rampNodes":[self.nodes[n] for n in sorted(ancestors) if self.nodes[n].get("ramp")],
                             "bumpNodes":[self.nodes[n] for n in sorted(ancestors) if self.nodes[n]["type"] == "ShaderNodeBump"]})
        walk(surface[0],[])
        return rows

def boolean_regions(expression):
    if isinstance(expression,(int,float)):
        return [[]] if expression == 1 else [] if expression == 0 else [[{"unsupportedScalar":expression}]]
    if expression.get("op") == "MULTIPLY":
        left,right = (boolean_regions(e) for e in expression["args"][:2])
        return [a+b for a,b in product(left,right)]
    if expression.get("op") == "MAXIMUM":
        return boolean_regions(expression["args"][0])+boolean_regions(expression["args"][1])
    if expression.get("op") in ("GREATER_THAN","LESS_THAN"):
        value,threshold = expression["args"][:2]
        if isinstance(threshold,(int,float)):
            return [[{"value":value,"comparison":expression["op"],"threshold":threshold}]]
    return [[{"unsupportedExpression":expression}]]

def readable_region(region):
    parts=[]
    for atom in region:
        if "value" not in atom:
            parts.append("UNRESOLVED")
            continue
        value=atom["value"]
        if isinstance(value,dict) and value.get("axis"):
            label=value.get("source","UNRESOLVED")+"."+value["axis"]
        elif isinstance(value,dict) and value.get("op")=="ABSOLUTE" and value["args"][0].get("axis"):
            arg=value["args"][0];label="abs("+arg.get("source","UNRESOLVED")+"."+arg["axis"]+")"
        else:
            label=json.dumps(value,separators=(",",":"))
        parts.append(f"{label} {'>' if atom['comparison']=='GREATER_THAN' else '<'} {atom['threshold']:.7f}")
    return "; ".join(parts) or "unbounded"

all_units={}
lines=["# Native surface-layer evidence — r01", "", "2026-11-22 · read-only derivation from fresh Blender snapshots. Native source bytes unchanged. No product approval or candidate edits.", "", "Each layer below lists its positive selection mask and excludes every higher-priority mask selected at factor 0 in the exact JSON. These are shader conditions, not room area takeoffs. Coordinate modules are the actual saved shader values; they are not independent manufacturer dimensions. All coordinates are model metres, not local finished-floor heights.", ""]
for unit in ("North","South"):
    data=json.loads((ROOT/"evidence/r01"/f"{unit}-native-baseline.json").read_text(encoding="utf-8"))
    image_info={row["name"]:row for row in data["images"]}
    unit_rows=[]
    lines += [f"## {unit}", ""]
    for material in data["tileMaterials"]:
        helper=Graph(material)
        layers=helper.leaves()
        for layer in layers:
            positives=[c for c in layer["conditions"] if c["selectedFactor"]==1]
            negatives=[c for c in layer["conditions"] if c["selectedFactor"]==0]
            layer["positiveRegions"]=[{"mix":c["mix"],"regions":boolean_regions(c["expression"])} for c in positives]
            layer["excludedHigherPriorityMasks"]=[c["mix"] for c in negatives]
            layer["imageEvidence"]=[{key:image_info[name][key] for key in ("name","sizePixels","depth","colorSpace","packed")} for name in layer["allUpstreamImages"]]
        row={"material":material["name"],"graphSha256":digest(material["graph"]),"properties":material["properties"],
             "objectUsers":material["objectUsers"],"layers":layers}
        unit_rows.append(row)
        lines += ["### "+material["name"], ""]
        for layer in layers:
            if not layer["allUpstreamImages"] and layer["excludedHigherPriorityMasks"]:
                continue
            lines.append(f"- Shader `{layer['shader']}`; albedo: "+(", ".join("`"+n+"`" for n in layer["albedoImages"]) or "numeric/original base")+".")
            for group in layer["positiveRegions"]:
                for index,region in enumerate(group["regions"],1):
                    lines.append(f"  - `{group['mix']}` region {index}: {readable_region(region)}.")
            if layer["excludedHigherPriorityMasks"]:
                lines.append("  - Exclude active higher masks: "+", ".join("`"+n+"`" for n in layer["excludedHigherPriorityMasks"])+".")
            if layer["coordinateModules"]:
                lines.append("  - World modules: "+"; ".join(f"{m['worldAxis']} {m['moduleM']:.7f} m at {m['originM']:.7f} m" for m in layer["coordinateModules"])+".")
        lines.append("")
    all_units[unit]=unit_rows
output=ROOT/"evidence/r01/surface-layers.json"
assert not output.exists()
output.write_text(json.dumps(all_units,indent=2,ensure_ascii=False),encoding="utf-8")
markdown=ROOT/"NATIVE_SURFACE_LAYERS.md"
assert not markdown.exists()
markdown.write_text("\n".join(lines),encoding="utf-8")
print(json.dumps({"status":"SURFACE_LAYER_EXTRACTION_COMPLETE","materials":sum(len(rows) for rows in all_units.values()),
                  "shaderLeaves":sum(len(row["layers"]) for rows in all_units.values() for row in rows),
                  "json":str(output),"readable":str(markdown)},ensure_ascii=False))
