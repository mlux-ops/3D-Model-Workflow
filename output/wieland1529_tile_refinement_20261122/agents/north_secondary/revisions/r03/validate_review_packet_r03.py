"""Freeze the bounded R03 review packet and check source/archival integrity."""
from pathlib import Path
import hashlib
import json
from datetime import datetime, timezone
import pymupdf

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parents[3]
FILES=[
    "SCHEMES.md","SOURCES.md","NATIVE_BASELINE.md","REVIEW_RESPONSE.md",
    "NORTH_BATH_2_VISUAL_BRIEF.md","NORTH_BATH_3_VISUAL_BRIEF.md",
    "SETOUT_AND_INTERFACES_R03.md","setout_inputs_r03.json",
    "NORTH_BATHS_VISUAL_BRIEF_R03.pdf","NORTH_BATH_2_VISUAL_BRIEF_R03.png",
    "NORTH_BATH_3_VISUAL_BRIEF_R03.png","visual_brief_receipt_r03.json",
]
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
records=[]
for name in FILES:
    path=ROOT/name
    if not path.is_file() or path.stat().st_size==0:
        raise ValueError("Missing or empty review file: "+name)
    records.append({"file":name,"bytes":path.stat().st_size,"sha256":sha(path)})
archive=ROOT/"revisions"/"r02"
archived=json.loads((archive/"manifest.json").read_text(encoding="utf-8"))
for item in archived:
    if sha(archive/item["file"])!=item["sha256"]:
        raise ValueError("R02 snapshot changed: "+item["file"])
visual=json.loads((ROOT/"visual_brief_receipt_r03.json").read_text(encoding="utf-8"))
if sha(ROOT/visual["pdf"])!=visual["sha256"]:
    raise ValueError("PDF no longer matches reviewed receipt")
for item in visual["page_renders"]:
    if sha(ROOT/item["file"])!=item["sha256"]:
        raise ValueError("Rendered page changed: "+item["file"])
for item in visual["source_images"]:
    if sha(PROJECT/Path(item["path"]))!=item["sha256"]:
        raise ValueError("Source image changed: "+item["path"])
setout=json.loads((ROOT/"setout_inputs_r03.json").read_text(encoding="utf-8"))
counts={}
for fixture in setout["fixtures"]:
    counts[fixture["room"]]=counts.get(fixture["room"],0)+1
if counts!={"Bath 2":7,"Bath 3":10}:
    raise ValueError("Unexpected source fixture inventory: "+repr(counts))
doc=pymupdf.open(ROOT/"NORTH_BATHS_VISUAL_BRIEF_R03.pdf")
if len(doc)!=2:
    raise ValueError("Expected one compact page per room")
text="\n".join(p.get_text() for p in doc)
for required in ["Soreno withdrawn","Cortar Clay","Cortar Grey","05216","101487718","NOT NATIVE CANDIDATE RENDERS"]:
    if required not in text:
        raise ValueError("Missing review disclosure: "+required)
doc.close()
packet={
    "revision":"R03","created_utc":datetime.now(timezone.utc).isoformat(),
    "purpose":"independent critique and technical re-review; not final delivery",
    "files":records,
    "checks":{"required_files":len(records),"r02_snapshots_preserved":len(archived),"source_image_hashes_unchanged":len(visual["source_images"]),"rendered_pages_match_receipt":2,"fixture_counts":counts,"actual_page_visual_review_recorded":visual.get("visual_review",{}).get("pages_inspected")==2},
    "gates":{"critic_r03":"pending","material_qa_r03":"pending","native_candidate_and_interfaces":"pending","deep_research_report_and_disposition":"pending","prime_signoff":"not received","owner_approval":"not claimed"},
    "source_model_or_schedule_edits_by_worker":False,
}
(ROOT/"REVIEW_PACKET_R03.json").write_text(json.dumps(packet,indent=2),encoding="utf-8")
lines=["# North secondary R03 — review packet","",
"**For independent re-review. No final approval, model implementation or procurement authorization.**","",
"Current choices: N2-A Cordova + Chalk; N2-B continuous Dove; N3-A continuous Sage; N3-B Capri Oyster. Cortar Clay/Grey room floors retained. Soreno withdrawn; Bath 3 pan unresolved.","",
"| File | SHA-256 |","|---|---|"]
for item in records:
    lines.append("| ["+item["file"]+"]("+item["file"]+") | "+item["sha256"]+" |")
lines+=["","Local packet checks: required files present; original R02 snapshot hashes preserved; all source image hashes unchanged; two PDF pages and PNG hashes match the actually viewed receipt; 7 Bath 2 and 10 Bath 3 fixture records preserved.","",
"Remaining gates: actual R03 critic and material QA, integrator measured faces/build-up and candidate appearance, external Deep Research report/disposition, prime signoff. Prime routing was last observed detached; queued requests do not establish review or authority.","",
"Point-by-point response: REVIEW_RESPONSE.md. Exact missing measurements and calculations: SETOUT_AND_INTERFACES_R03.md. No author score or technical PASS is self-issued.",""]
(ROOT/"REVIEW_PACKET_R03.md").write_text("\n".join(lines),encoding="utf-8")
print(json.dumps({"status":"bounded review packet prepared; release gates pending","checks":packet["checks"],"schemes_sha256":records[0]["sha256"],"pdf_sha256":visual["sha256"],"manifest":"REVIEW_PACKET_R03.json"}))
