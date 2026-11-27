"""Preserve the exact text briefs and image references examined by the critic."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import argparse

root = Path(__file__).resolve().parent
agents = root.parent
parser = argparse.ArgumentParser()
parser.add_argument("--group", choices=["initial", "south", "north_followup", "revision_one", "revision_two", "relief_followup", "house_r06"], default="initial")
selected = parser.parse_args().group
folder = {"initial": "gate2_r01", "south": "gate2_south_r02", "north_followup": "gate2_north_followup", "revision_one": "gate2_revision_one", "revision_two": "gate2_revision_two", "relief_followup": "source_relief_r04", "house_r06": "house_coordination_r06"}[selected]
destination = root / "evidence" / folder
destination.mkdir(parents=True, exist_ok=True)
sources = [
    "north_secondary/SCHEMES.md", "north_secondary/SOURCES.md",
    "north_compact/SCHEMES.md", "north_compact/SOURCES.md", "north_compact/LAYOUT_DETAILS.md",
    "powder_rooms/SCHEMES.md", "powder_rooms/SOURCES.md",
    "powder_rooms/NORTH_POWDER_ELEVATIONS_review.png", "powder_rooms/SOUTH_POWDER_ELEVATIONS_review.png",
    "south_bath4/SCHEMES.md", "south_bath4/HOUSE_PALETTE.md",
    "material_qa/MATERIAL_CANDIDATE_QA.md",
]
if selected == "south":
    sources = [
        "south_secondary/SCHEMES.md", "south_secondary/SOURCES.md",
        "south_secondary/evidence/milestone-dust-blue-face04.jpg",
        "south_secondary/evidence/milestone-sand-face03.jpg",
        "south_secondary/evidence/factory-swatch-receipts.json",
    ]
elif selected == "north_followup":
    sources = [
        "north_compact/SCHEMES.md", "north_compact/REVIEW_RESPONSE.md", "north_compact/PRODUCT_HOLDS.md",
        "north_secondary/SCHEMES.md", "north_secondary/REVIEW_RESPONSE.md",
        "north_secondary/NORTH_BATH_2_VISUAL_BRIEF_R02.png", "north_secondary/NORTH_BATH_3_VISUAL_BRIEF_R02.png",
    ]
elif selected == "revision_one":
    sources = [
        "north_compact/SCHEMES.md", "north_compact/SOURCES.md", "north_compact/PRODUCT_HOLDS.md",
        "north_compact/GATE2_RESPONSE_R04.md", "north_compact/review_r04/BUILD_MANIFEST.json",
        "north_compact/review_r04/plate_01.png", "north_compact/review_r04/plate_02.png", "north_compact/review_r04/plate_03.png",
        "south_secondary/SCHEMES.md", "south_secondary/SOURCES.md", "south_secondary/CRITIC_RESPONSE_R03.md",
        "south_secondary/NATIVE_COORDINATION.md", "south_secondary/evidence/factory-swatch-receipts.json",
        "south_secondary/evidence/milestone-jasper-face04.jpg", "south_secondary/evidence/milestone-sand-24x24-face09.jpg",
    ]
elif selected == "revision_two":
    sources = [
        "north_secondary/SCHEMES.md", "north_secondary/SOURCES.md", "north_secondary/REVIEW_RESPONSE.md",
        "north_secondary/SETOUT_AND_INTERFACES_R03.md", "north_secondary/NORTH_BATH_2_VISUAL_BRIEF_R03.png",
        "north_secondary/NORTH_BATH_3_VISUAL_BRIEF_R03.png", "north_secondary/evidence/elm_cozy_chalk.jpg",
        "north_secondary/evidence/capri_oyster_detail.jpg", "north_secondary/evidence/r03_capture_receipts.json",
        "powder_rooms/SCHEMES.md", "powder_rooms/SOURCES.md", "powder_rooms/CRITIC_RESPONSE_R02.md",
        "powder_rooms/NATIVE_EVIDENCE_ADDENDUM_R02A.md", "powder_rooms/MIRROR_EDGE_CONTROL.md",
        "powder_rooms/POWDER_FACE_EVIDENCE_R02A_review.png", "powder_rooms/NORTH_POWDER_ELEVATIONS_review.png",
        "powder_rooms/SOUTH_POWDER_ELEVATIONS_review.png", "powder_rooms/references/elm_cortar_terra_face.jpg",
        "powder_rooms/NORTH_B_REPLACEMENT_FETCH.json", "south_bath4/SCHEMES.md",
        "south_bath4/FACE_AND_MOUNT_REVIEW.md", "south_bath4/REVIEW_RESPONSE.md", "south_bath4/HOUSE_PALETTE.md",
        "material_qa/MATERIAL_CANDIDATE_QA.md",
    ]
elif selected == "relief_followup":
    sources = [
        "south_bath4/SOURCE_IMAGE_ADDENDUM_R04.md", "south_bath4/REVIEW_HANDOFF.md",
        "south_bath4/evidence/cuit_official_archive_r01/RECEIPT.json",
        "south_bath4/evidence/cuit_official_archive_r01/pz-living-ceramics-cuit-wall-bone-reed-00-hr.png",
        "south_bath4/evidence/cuit_official_archive_r01/pz-living-ceramics-cuit-wall-bone-ribbed-00-hr.png",
        "south_bath4/evidence/cuit_official_archive_r01/pz-living-ceramics-cuit-wall-clay-ribbed-00-hr.png",
        "south_bath4/evidence/cuit_official_archive_r01/amb-living-ceramics-cuit-wall-clay-ribbed-00-hr.png",
        "visualization/CANDIDATE_ASSET_REVIEW.md",
    ]
elif selected == "house_r06":
    sources = [
        "south_bath4/HOUSE_PALETTE.md", "south_bath4/SCHEMES.md",
        "south_bath4/REVIEW_RESPONSE.md", "south_bath4/REVIEW_HANDOFF.md",
    ]
receipt = []
for relative in sources:
    source = agents / relative
    data = source.read_bytes()
    target = destination / relative.replace("/", "__")
    if target.exists() and target.read_bytes() != data:
        raise RuntimeError(f"Existing immutable review snapshot differs: {target.name}")
    if not target.exists():
        target.write_bytes(data)
    receipt.append({
        "source": relative, "snapshot": str(target.relative_to(root)), "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
        "source_modified_utc": datetime.fromtimestamp(source.stat().st_mtime, timezone.utc).isoformat(),
    })
record = {"captured_utc": datetime.now(timezone.utc).isoformat(), "files": receipt}
receipt_path = destination / "INPUT_RECEIPT.json"
receipt_path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"receipt": str(receipt_path), "files": len(receipt), "scheme_files": [r for r in receipt if r["source"].endswith("/SCHEMES.md")]}, indent=2))
