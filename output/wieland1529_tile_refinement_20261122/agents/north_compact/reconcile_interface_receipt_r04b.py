"""Reconcile independent native interface receipts without opening any model."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

ROOT = Path(__file__).resolve().parent
OTHER = ROOT.parent / "visualization" / "evidence" / "interfaces_r01"
paths = {
    "probe": OTHER / "North-interface-probe.json",
    "summary": OTHER / "interface-summary.json",
    "findings": OTHER / "interface-findings.json",
    "setout": ROOT / "COMPACT_SETOUT_BASIS.json",
}
data = {key: json.loads(path.read_text(encoding="utf-8")) for key, path in paths.items()}
unit = data["summary"]["units"]["North"]
rooms = {"Bath 4", "Powder 2"}
powder = next(row for row in data["findings"]["powderFlanks"] if row["unit"] == "North" and row["room"] == "Powder 2")
closures = [row for row in data["findings"]["roomClosures"] if row["unit"] == "North" and row["room"] in rooms]
old = data["setout"]
flanks = old["powderAboveCounterFlanks"]
width_deltas = {
    "viewerLeftXMaxMm": powder["rightFlankMm"] - flanks[0]["widthMm"],
    "viewerRightXMinMm": powder["leftFlankMm"] - flanks[1]["widthMm"],
}
powder_closure = next(row for row in closures if row["room"] == "Powder 2")
mirror_top = old["derived"]["powderMirrorTopZ"]
record = {
    "checkedUtc": datetime.now(timezone.utc).isoformat(),
    "status": "AUTHOR_RECONCILIATION_OF_INDEPENDENT_READ_ONLY_EVIDENCE_NOT_TECHNICAL_PASS",
    "inputs": [{"role": key, "file": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} for key, path in paths.items()],
    "sameSourceBlend": data["probe"]["sourceSha256"] == old["sourceBlendSha256"],
    "sourceBlendSha256": data["probe"]["sourceSha256"],
    "independentProbeStatus": data["probe"]["status"],
    "powderFlanks": powder,
    "flankWidthDeltasMm": width_deltas,
    "powderCeilingMinusMirrorTopMmRange": [(value-mirror_top)*1000 for value in powder_closure["overheadZ"]],
    "roomClosures": closures,
    "rooms": [row for row in unit["rooms"] if row["name"] in rooms],
    "assemblies": [row for row in unit["assemblies"] if row["room"] in rooms],
    "limits": ["Native geometric evidence only; no measured field or manufacturer mounting section.", "No source, model, geometry, material, image or schedule was changed.", "Material/profile, exact finish scope, physical build-up and prime authorization remain open."],
}
dest = ROOT / "INTERFACE_RECEIPT_EXTRACT_R04B.json"
dest.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
contacts = {row["name"] for row in old["bath4SetoutStudy"]["tileContactEnvelopeCandidates"]}
selected_parts = []
for assembly in record["assemblies"]:
    for part in assembly["parts"]:
        if part["object"] in contacts or assembly.get("sku") == "41746340":
            selected_parts.append({"assemblyId": assembly["assemblyId"], "room": assembly["room"], "sku": assembly["sku"], "part": part})
(ROOT / "INTERFACE_CONTACTS_R04B.json").write_text(json.dumps(selected_parts, indent=2) + "\n", encoding="utf-8")
prior_contacts = {row["name"]: row for row in old["bath4SetoutStudy"]["tileContactEnvelopeCandidates"]}
grid = old["bath4SetoutStudy"]
grids = {
    "B_vertical_2mm_joint": (0, grid["B598mmFullTileCentredOnRetainedHeadArm"]["fieldJointCentresX"]),
    "A_horizontal_2mm_joint": (2, grid["sharedStepDatumStudy"]["AHorizontalJointCentresZ"]),
    "B_horizontal_2mm_joint": (2, grid["sharedStepDatumStudy"]["BHorizontalJointCentresZ"]),
}
comparisons = []
for item in selected_parts:
    part = item["part"]
    if part["object"] not in prior_contacts:
        continue
    prior = prior_contacts[part["object"]]["bounds"]
    now = part["worldBounds"]
    checks = {}
    for label, (axis, centres) in grids.items():
        low, high = now[axis]
        half_joint = 0.001
        checks[label] = {
            "overlap": any(c+half_joint >= low and c-half_joint <= high for c in centres),
            "minimumEnvelopeToJointStripGapMm": min(max(low-c, c-high, 0)*1000-1 for c in centres),
        }
    comparisons.append({
        "object": part["object"],
        "maxWorldBoundsDifferenceMm": max(abs(now[a][b]-prior[a][b])*1000 for a in range(3) for b in range(2)),
        "jointChecks": checks,
        "sourcePlaneContactCandidates": part["sourcePlaneContactCandidates"],
    })
contact_result = {
    "checkedUtc": datetime.now(timezone.utc).isoformat(),
    "status": "CONDITIONAL_GRID_AGAINST_FRESH_NATIVE_ENVELOPES_NOT_MANUFACTURER_OR_ASSEMBLY_ACCEPTANCE",
    "sourceBlendSha256": record["sourceBlendSha256"],
    "sameSourceBlend": record["sameSourceBlend"],
    "sourceProbeSha256": next(row["sha256"] for row in record["inputs"] if row["role"] == "probe"),
    "comparisons": comparisons,
    "comparedContactCount": len(comparisons),
    "allFourEnvelopeBoundsMatch": len(comparisons) == 4 and all(row["maxWorldBoundsDifferenceMm"] == 0 for row in comparisons),
    "any2mmJointOverlap": any(check["overlap"] for row in comparisons for check in row["jointChecks"].values()),
    "limits": ["Field joints only; movement/edge/corner allowances remain open.", "World bounds are conservative native envelopes, not fixing holes or manufacturer bearing dimensions.", "No model or fixture was changed; study course/finish extents remain provisional."],
}
(ROOT / "CONTACT_SETOUT_RECONCILIATION_R04B.json").write_text(json.dumps(contact_result, indent=2) + "\n", encoding="utf-8")
print(json.dumps({
    "output": str(dest), "outputBytes": dest.stat().st_size,
    "sameSourceBlend": record["sameSourceBlend"], "probeStatus": record["independentProbeStatus"],
    "widthDeltasMm": width_deltas,
    "ceilingMinusMirrorTopMmRange": record["powderCeilingMinusMirrorTopMmRange"],
    "assemblies": len(record["assemblies"]),
    "allFourContactBoundsMatch": contact_result["allFourEnvelopeBoundsMatch"],
    "any2mmJointOverlap": contact_result["any2mmJointOverlap"],
    "selectedPartNamesAndKeys": [{"name": row["part"]["object"], "keys": list(row["part"])} for row in selected_parts],
}, indent=2))
