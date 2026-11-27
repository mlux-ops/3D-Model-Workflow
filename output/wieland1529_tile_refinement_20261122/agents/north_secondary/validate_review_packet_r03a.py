"""Validate and freeze R03A review inputs; no independent acceptance is inferred."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[3]
FILES = [
    "SCHEMES.md", "SOURCES.md", "NATIVE_BASELINE.md", "REVIEW_RESPONSE.md",
    "NORTH_BATH_2_VISUAL_BRIEF.md", "NORTH_BATH_3_VISUAL_BRIEF.md",
    "SETOUT_AND_INTERFACES_R03.md", "R03A_MEASURED_ADDENDUM.md",
    "setout_inputs_r03.json", "evidence/R03A_SOURCE_FACES.json", "CAPRI_SET_OUT_R03A.json",
    "NORTH_BATHS_VISUAL_BRIEF_R03A.pdf", "NORTH_BATH_2_VISUAL_BRIEF_R03A.png",
    "NORTH_BATH_3_VISUAL_BRIEF_R03A.png", "visual_brief_receipt_r03a.json",
    "MEASURED_LAYOUT_R03A.pdf", "NORTH_BATH_2_MEASURED_LAYOUT_R03A.png",
    "NORTH_BATH_3_MEASURED_LAYOUT_R03A.png", "measured_layout_receipt_r03a.json",
    "derive_r03a_faces.py", "prepare_r03a_revision.py", "build_visual_briefs_r03a.py",
    "build_measured_layout_r03a.py", "validate_review_packet_r03a.py",
]
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def near(actual, expected, label, tolerance=0.001):
    if abs(actual-expected)>tolerance:
        raise ValueError(f"{label}: {actual} differs from {expected}")

def read_json(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))

archives = {}
for revision in ["r02", "r03"]:
    folder = ROOT/"revisions"/revision
    archived = json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
    for item in archived:
        if sha(folder/item["file"])!=item["sha256"]:
            raise ValueError(f"{revision} snapshot changed: {item['file']}")
    archives[revision] = len(archived)

faces = read_json("evidence/R03A_SOURCE_FACES.json")
calc = read_json("CAPRI_SET_OUT_R03A.json")
setout = read_json("setout_inputs_r03.json")
assert sha(ROOT/"evidence/R03A_SOURCE_FACES.json")==calc["source_face_sha256"]
assert not any(t["acceptedFinishExtent"] for t in faces["targets"])
for source in faces["sources"]:
    if sha(Path(source["path"]))!=source["sha256"]:
        raise ValueError("Parent source evidence changed: "+source["path"])
counts = {}
for f in setout["fixtures"]:
    counts[f["room"]] = counts.get(f["room"], 0)+1
assert counts=={"Bath 2":7, "Bath 3":10}, counts
assert faces["sourceBlendSha256"]==calc["source_model_sha256"]==setout["source_sha256"]

west = next(p for p in faces["northBath3TilePlanes"] if p["axis"]=="X" and p["normalSign"]==1)
back = next(p for p in faces["northBath3TilePlanes"] if p["axis"]=="Y")
dims = calc["source_plane_dimensions_mm"]
near((back["boundsMetres"][0][1]-back["boundsMetres"][0][0])*1000, dims["back_width"], "back source width")
near((west["boundsMetres"][1][1]-west["boundsMetres"][1][0])*1000, dims["side_width"], "side source width")
near((west["boundsMetres"][2][1]-west["boundsMetres"][2][0])*1000, dims["height"], "liner source height")
tile = calc["capri"]
gap, joint = tile["provisional_perimeter_gap_mm"], tile["field_joint_mm"]
assert tile["perimeter_gap_approved"] is False
assert tile["piece_count_is_procurement_quantity"] is False
near(sum(c["body_height_mm"] for c in tile["courses"])+4*joint+2*gap, dims["height"], "course closure")
near(2*tile["back_body_cut_width_mm"]+joint+2*gap, dims["back_width"], "back closure")
near(tile["side_body_cut_width_mm"]+2*gap, dims["side_width"], "side closure")
assert all(0<c["body_height_mm"]<=tile["listed_body_mm"][0] for c in tile["courses"])
assert max(tile["back_body_cut_width_mm"],tile["side_body_cut_width_mm"])<=tile["listed_body_mm"][1]
valve = next(f for f in setout["fixtures"] if f["room"]=="Bath 3" and f["sku"].startswith("T755110"))
arm = next(f for f in setout["fixtures"] if f["room"]=="Bath 3" and f["sku"]=="RP71648BNX")
near((valve["bounds_m"][2][0]-dims["bottom_world_z_m"])*1000-(tile["joints"][1]["center_from_source_liner_mm"]+joint/2), calc["checks"]["valve_plate_to_nearest_lower_joint_edge_mm"], "valve envelope")
near((tile["joints"][3]["center_from_source_liner_mm"]-joint/2)-(arm["bounds_m"][2][1]-dims["bottom_world_z_m"])*1000, calc["checks"]["arm_envelope_to_nearest_upper_joint_edge_mm"], "arm envelope")

visual = read_json("visual_brief_receipt_r03a.json")
measured = read_json("measured_layout_receipt_r03a.json")
rendered_count = 0
for receipt in [visual, measured]:
    assert sha(ROOT/receipt["pdf"])==receipt["sha256"]
    assert receipt["visual_review"]["pages_inspected"]==2
    assert receipt["visual_review"]["candidate_native_render"] is False
    doc = pymupdf.open(ROOT/receipt["pdf"])
    assert len(doc)==receipt["pages"]==2
    for page, item in zip(doc, receipt["page_renders"]):
        png = ROOT/item["file"]
        assert sha(png)==item["sha256"]
        pix = page.get_pixmap(matrix=pymupdf.Matrix(1.35,1.35))
        with Image.open(png) as image:
            assert image.size==(pix.width,pix.height)
            assert image.convert("RGB").tobytes()==pix.samples, "PDF/page pixels differ"
        rendered_count += 1
    doc.close()
for source in visual["source_images"]:
    assert sha(PROJECT/source["path"])==source["sha256"], source["path"]
assert measured["source_face_sha256"]==sha(ROOT/"evidence/R03A_SOURCE_FACES.json")
assert measured["calculation_sha256"]==sha(ROOT/"CAPRI_SET_OUT_R03A.json")
assert measured["fixture_inputs_sha256"]==sha(ROOT/"setout_inputs_r03.json")

critic_path = ROOT.parent/"luxury_critic"/"REVISION_REVIEW_R03.md"
critic = critic_path.read_text(encoding="utf-8")
reviewed_r03 = sha(ROOT/"revisions"/"r03"/"SCHEMES.md")
assert reviewed_r03 in critic, "Critic review does not identify preserved R03"
for score in ["7.375", "7.325", "7.525"]:
    assert score in critic
response = (ROOT/"REVIEW_RESPONSE.md").read_text(encoding="utf-8")
assert "Latest independent review and R03A disposition" in response
assert "No R03A critic score" in response
addendum = (ROOT/"R03A_MEASURED_ADDENDUM.md").read_text(encoding="utf-8")
missing = [item for item in ["457.200", "88.899612", "101487718", "not final approval"] if item not in addendum]
if missing:
    raise ValueError("Missing addendum disclosure: " + repr(missing))

records = []
for name in FILES:
    path = ROOT/name
    assert path.is_file() and path.stat().st_size>0, name
    records.append({"file":name, "bytes":path.stat().st_size, "sha256":sha(path)})
packet = {
    "revision":"R03A", "created_utc":datetime.now(timezone.utc).isoformat(),
    "purpose":"bounded independent re-review; not final delivery, native implementation or procurement",
    "files":records,
    "checks":{
        "required_files":len(records), "preserved_archives":archives,
        "parent_source_json_hashes_unchanged":len(faces["sources"]),
        "source_image_hashes_unchanged":len(visual["source_images"]),
        "actual_reviewed_pages_match_pdf_pixels":rendered_count,
        "fixture_counts":counts, "source_finish_extents_accepted":False,
        "conditional_cut_arithmetic_recomputed":True,
        "numerical_comparison_tolerance_mm":0.001,
        "numerical_tolerance_is_construction_tolerance":False,
    },
    "independent_review":{
        "file":str(critic_path), "sha256":sha(critic_path),
        "reviewed_revision":"R03", "reviewed_schemes_sha256":reviewed_r03,
        "scores":{"N2-A":7.375,"N2-B":7.325,"N3-A":7.525,"N3-B":7.375},
        "all_verdicts":"REVISE", "r03a_disposition":"REVIEW_RESPONSE.md; no transferred score",
    },
    "gates":{
        "critic_r03a":"pending", "material_qa_r03a":"pending",
        "native_candidate_full_room_proof":"pending",
        "authentic_faces_and_current_supplied_identity":"pending",
        "finish_sections_clipping_and_point_drain_pan":"pending",
        "deep_research_report_and_disposition":"pending",
        "prime_signoff":"not received", "owner_approval":"not claimed",
    },
    "source_model_or_schedule_edits_by_worker":False,
}
(ROOT/"REVIEW_PACKET_R03A.json").write_text(json.dumps(packet,indent=2),encoding="utf-8")
lines = [
    "# North secondary R03A — measured review packet", "",
    "**Independent re-review requested. No model-authoring, procurement, owner approval or final signoff.**", "",
    "Start with NORTH_BATHS_VISUAL_BRIEF_R03A.pdf for the four source-backed options and MEASURED_LAYOUT_R03A.pdf for the exact source limits and conditional Capri cuts. These are source comparisons and measured diagrams, not implemented candidate room renders.", "",
    "N2-A now uses Cordova on the back/recess and low wet return, with Chalk across the actual continuous controls/vanity plane. N2-B remains continuous Dove. N3-A remains Sage and N3-B remains exact Capri Oyster 101487718. Cortar Clay/Grey room floors are retained; the point-drain pan remains unresolved.", "",
    "Actual R03 critic review: N2-A 7.375, N2-B 7.325, N3-A 7.525, N3-B 7.375; all REVISE. REVIEW_RESPONSE.md dispositions each latest requirement. R03A's changed extent and measured evidence are unscored.", "",
    "Measured closures: Bath 2 niche height/depth and actual low cap; shared controls/vanity plane; all six Bath 3 tile polygons; dry-plane continuity behind the faucet. Remaining physical finish sections and field conditions are not inferred from those model dimensions.", "",
    "| File | SHA-256 |", "|---|---|",
]
lines += ["| ["+f["file"]+"]("+f["file"]+") | "+f["sha256"]+" |" for f in records]
lines += [
    "", "Validation: 24 packet files; 8 R02 and 16 R03 archival files unchanged; two parent source JSON hashes and thirteen image hashes unchanged; four actually inspected page images match their PDF pixels; seven Bath 2 and ten Bath 3 fixture records retained. Source dimensions, conditional course closure and valve/arm envelope arithmetic recomputed. The 0.001 mm comparison tolerance is numerical only.", "",
    "Open gates: current independent material QA, R03A critique, genuine face sets/current supplied items, final finish clipping/sections and pan decision, actual complete-room candidate comparisons, external Deep Research disposition and prime signoff. No previous conditional QA or critic score is transferred.", "",
    "No source Blender model, Revit model, live schedule, fixture placement, camera or light was changed by this worker. All authored work remains inside north_secondary except the required central error log.", "",
]
(ROOT/"REVIEW_PACKET_R03A.md").write_text("\n".join(lines),encoding="utf-8")
print(json.dumps({"status":"R03A review packet validated; release gates remain open","checks":packet["checks"],"schemes_sha256":records[0]["sha256"],"visual_pdf_sha256":visual["sha256"],"measured_pdf_sha256":measured["sha256"],"manifest":"REVIEW_PACKET_R03A.json"}))
