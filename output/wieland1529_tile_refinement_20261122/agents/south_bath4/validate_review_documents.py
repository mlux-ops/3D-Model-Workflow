"""Check current report links, room coverage and frozen-source integrity."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime, timezone
from urllib.parse import unquote
import json
import re

OWN = Path(__file__).resolve().parent
OUT = OWN / "evidence" / "document_review_check_r03c_r08.json"
DOCS = ["SCHEMES.md", "HOUSE_PALETTE.md", "REVIEW_RESPONSE.md", "REVIEW_HANDOFF.md", "FACE_AND_MOUNT_REVIEW.md", "VISUAL_REVIEW_NOTES.md", "SOURCE_IMAGE_ADDENDUM_R04.md", "CURRENT_INTERFACE_DISPOSITION.md", "DEEP_RESEARCH_DISPOSITION.md", "CANDIDATE_IDENTITY_R08.md", "FACE_IDENTITY_R08.md"]
report = {"checked_utc": datetime.now(timezone.utc).isoformat(), "scope": "Document and receipt integrity only; not product, construction, native or design acceptance", "documents": [], "local_links": [], "missing_links": [], "tables": [], "source_snapshots": [], "native_receipts": [], "appearance_originals": [], "candidate_review_matches": [], "candidate_brief_hashes": []}
texts = {}
for name in DOCS:
    path = OWN / name
    data = path.read_bytes()
    text = data.decode("utf-8-sig")
    texts[name] = text
    report["documents"].append({"file": name, "bytes": len(data), "sha256": sha256(data).hexdigest()})
    for match in re.finditer(r"\[[^\]]*\]\(([^\s)]+)\)", text):
        target = match.group(1)
        if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("#"):
            continue
        raw_path = unquote(target.split("#", 1)[0])
        resolved = (path.parent / raw_path).resolve()
        generated_receipt = resolved == OUT.resolve()
        exists = resolved.is_file() or generated_receipt
        item = {"document": name, "target": target, "exists": exists, "written_by_this_check": generated_receipt}
        report["local_links"].append(item)
        if not exists:
            report["missing_links"].append(item)

expected = {"northprimary", "northbath2", "northbath3", "northbath4", "northmainpowder", "northlowerpowder", "southprimary", "southbath2", "southbath3", "southbath4", "southpowder"}
house = texts["HOUSE_PALETTE.md"]
for heading in ["## Model / schedule / proposal matrix", "### Exact revision and independent review state", "## Transitions, fixture coordination, cost and maintenance"]:
    section = house[house.index(heading):]
    rows = []
    started = False
    for line in section.splitlines()[1:]:
        if line.startswith("|"):
            rows.append(line)
            started = True
        elif started:
            break
    body = rows[2:]
    names = [re.sub(r"[^a-z0-9]", "", line.split("|")[1].lower()) for line in body]
    report["tables"].append({"heading": heading, "rows": len(body), "unique_rooms": len(set(names)), "correct_room_set": set(names) == expected})

for batch in ["coordination_r04", "coordination_r06", "coordination_r07", "coordination_r08"]:
    snapshots = OWN / "evidence" / batch
    receipt = json.loads((snapshots / "INPUT_RECEIPT.json").read_text(encoding="utf-8"))
    for item in receipt["files"]:
        data = (snapshots / item["snapshot"]).read_bytes()
        report["source_snapshots"].append({"batch": batch, "file": item["snapshot"], "hash_matches": sha256(data).hexdigest() == item["sha256"], "size_matches": len(data) == item["bytes"]})
    for item in receipt.get("native_receipts_verified", []):
        data = (OWN.parent / item["source"]).read_bytes()
        report["native_receipts"].append({"file": item["source"], "hash_matches": sha256(data).hexdigest() == item["sha256"], "size_matches": len(data) == item["bytes"]})

face_manifest = json.loads((OWN / "evidence/coordination_r08/FACE_IDENTITY.json").read_text(encoding="utf-8"))
for item in face_manifest["faces"]:
    data = (OWN.parent / item["original_path_from_agents"]).read_bytes()
    report["appearance_originals"].append({"face_id": item["face_id"], "hash_matches": sha256(data).hexdigest() == item["sha256"], "size_matches": len(data) == item["bytes"], "native_map_accepted": item["native_map_accepted"]})

critic_text = (OWN / "evidence/coordination_r06/luxury_critic__REVIEW_REGISTER.md").read_text(encoding="utf-8")
critic_scores = {}
for line in critic_text.splitlines():
    fields = [part.strip() for part in line.split("|")]
    if len(fields) != 8:
        continue
    identity = re.search(r"/\s+([NS][A-Z0-9-]*-[AB])(?:;|\s)", fields[3])
    if identity and re.fullmatch(r"\d+\.\d{3}", fields[5]):
        critic_scores[identity.group(1)] = {"score": fields[5], "verdict": fields[6], "version": fields[3]}
candidate_ids = []
for line in texts["CANDIDATE_IDENTITY_R08.md"].splitlines():
    fields = [part.strip() for part in line.split("|")]
    if len(fields) != 7:
        continue
    identity = re.match(r"\*\*([NS][A-Z0-9-]*-[AB]) /", fields[1])
    if not identity:
        continue
    key = identity.group(1)
    candidate_ids.append(key)
    score = re.search(r"\*\*(\d+\.\d{3}) / REVISE", fields[5])
    original = critic_scores.get(key)
    face_ids = re.findall(r"\bF\d{2}\b", fields[4])
    report["candidate_review_matches"].append({"candidate_id": key, "score": score.group(1) if score else None, "critic": original, "matches_actual_review": bool(score and original and score.group(1) == original["score"] and original["verdict"].startswith("REVISE")), "face_ids": face_ids, "faces_resolve": bool(face_ids) and set(face_ids).issubset({x["face_id"] for x in face_manifest["faces"]})})
intake = json.loads((OWN / "evidence/coordination_r08/INPUT_RECEIPT.json").read_text(encoding="utf-8"))
for item in intake["files"]:
    if "SCHEMES" in item["snapshot"]:
        report["candidate_brief_hashes"].append({"file": item["snapshot"], "sha256": item["sha256"], "printed_in_register": item["sha256"] in texts["CANDIDATE_IDENTITY_R08.md"]})
report["candidate_coverage"] = {"candidate_rows": len(candidate_ids), "unique_ids": len(set(candidate_ids)), "matches_exact_critic_id_set": set(candidate_ids) == set(critic_scores), "critic_rows": len(critic_scores)}
report["document_integrity_ok"] = not report["missing_links"] and all(x["rows"] == 11 and x["unique_rooms"] == 11 and x["correct_room_set"] for x in report["tables"]) and all(x["hash_matches"] and x["size_matches"] for x in report["source_snapshots"] + report["native_receipts"] + report["appearance_originals"]) and len(candidate_ids) == len(set(candidate_ids)) == len(critic_scores) == 18 and set(candidate_ids) == set(critic_scores) and all(x["matches_actual_review"] and x["faces_resolve"] for x in report["candidate_review_matches"]) and len(report["candidate_brief_hashes"]) == 5 and all(x["printed_in_register"] for x in report["candidate_brief_hashes"]) and len(face_manifest["faces"]) == 18 and all(not x["native_map_accepted"] for x in face_manifest["faces"])
OUT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(json.dumps({"document_integrity_ok": report["document_integrity_ok"], "documents": len(report["documents"]), "local_links": len(report["local_links"]), "missing_links": report["missing_links"], "room_tables": report["tables"], "frozen_sources": len(report["source_snapshots"]), "native_receipts": len(report["native_receipts"]), "appearance_originals": len(report["appearance_originals"]), "candidate_coverage": report["candidate_coverage"], "candidate_scores_match_frozen_critic": all(x["matches_actual_review"] for x in report["candidate_review_matches"]), "five_brief_hashes_printed": len(report["candidate_brief_hashes"]) == 5 and all(x["printed_in_register"] for x in report["candidate_brief_hashes"]), "scope": report["scope"]}, ensure_ascii=False, indent=2))
raise SystemExit(0 if report["document_integrity_ok"] else 1)
