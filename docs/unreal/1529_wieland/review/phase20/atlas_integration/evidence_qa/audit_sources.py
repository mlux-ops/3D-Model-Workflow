"""Read-only provenance/coverage audit; writes results only inside evidence_qa."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ATLAS = Path(r"C:\Users\cowey\Downloads\Wieland + Wells — Façade Atlas _ Agent Handoff-20261116T023622Z-1-001\Wieland + Wells — Façade Atlas _ Agent Handoff")
HERE = Path(__file__).resolve().parent
ZONE = ["wieland_north", "wieland_south", "wells_north", "wells_south"]
FILE_KEYS = {"wieland_north": "primary_file", "wieland_south": "primary_image", "wells_north": "local_images", "wells_south": "facade_image_file"}
rows = []
for zone in ZONE:
    folder = ATLAS / "research" / zone
    with (folder / "manifest.csv").open(encoding="utf-8-sig", newline="") as f:
        records = list(csv.DictReader(f))
    for record in records:
        ref = record.get(FILE_KEYS[zone], "") or ""
        paths = [x.strip() for x in ref.replace("|", ";").split(";") if x.strip()]
        checks = []
        for path in paths:
            local = folder / path
            if local.is_file():
                digest = hashlib.sha256(local.read_bytes()).hexdigest()
                checks.append({"file": path, "exists": True, "sha256": digest, "bytes": local.stat().st_size})
            else:
                checks.append({"file": path, "exists": False})
        rows.append({"zone": zone, "address": record.get("address", ""), "photos": checks, "record": record})

hashes = defaultdict(list)
for item in rows:
    for photo in item["photos"]:
        if photo["exists"]:
            hashes[photo["sha256"]].append((item["zone"],item["address"],photo["file"]))
dups = {hash_value: members for hash_value,members in hashes.items() if len(members)>1}
image_urls = []
for item in rows:
    for k,v in item["record"].items():
        if isinstance(v,str) and any(q in k for q in ("url", "source_page")) and v:
            if any(p in v.lower() for p in ("google.com/maps", "streetview", "googleusercontent", "gstatic")):
                image_urls.append({"zone":item["zone"],"address":item["address"],"field":k,"url":v[:250]})
snapshot = json.loads((HERE.parent / "ue_snapshot_20261115.json").read_text(encoding="utf-8"))
actors = snapshot["actors"]
samples = actors[:3]
out = {
    "research_source": str(ATLAS),
    "zones": {z:{"manifest_rows":sum(x["zone"]==z for x in rows),"with_file_reference":sum(x["zone"]==z and bool(x["photos"]) for x in rows),"verified_file_records":sum(x["zone"]==z and any(y["exists"] for y in x["photos"]) for x in rows),"missing_referenced_files":sum(x["zone"]==z for x in rows for y in x["photos"] if not y["exists"])} for z in ZONE},
    "exact_hash_duplicates":dups,
    "google_related_fields":image_urls,
    "image_records": [{"zone":r["zone"],"address":r["address"],"photos":r["photos"]} for r in rows if r["photos"]],
    "scene_snapshot": {"utc":snapshot.get("utc"),"level":snapshot.get("level"),"actor_count":snapshot.get("actor_count"),"record_count":snapshot.get("record_count"),"actual_actors":len(actors),"errors":snapshot.get("errors"),"sample_fields":[list(s.keys()) for s in samples]},
}
(HERE / "audit_machine_results.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({k:v for k,v in out.items() if k not in ("image_records",)},indent=2,ensure_ascii=False)[:11000])
