"""Read existing integrator JSON only; do not open Blender or mutate native files."""
from pathlib import Path
import hashlib, json

here = Path(__file__).resolve().parent
source_dir = here.parent / "visualization" / "evidence" / "r01"
probe_path = source_dir / "South-room-face-probe.json"
baseline_path = source_dir / "South-native-baseline.json"
probe = json.loads(probe_path.read_text(encoding="utf-8"))
baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
room = next((r for r in probe.get("rooms",[]) if str(r.get("name","")).lower().replace(" ","")=="bath4"),None)
if room is None:
    print(json.dumps({"rooms":[{"id":r.get("id"),"name":r.get("name")} for r in probe.get("rooms",[])]},indent=2))
    raise SystemExit(0)
out = here / "evidence"
subset = {"status":"READ_ONLY_DERIVATION_OF_INTEGRATOR_EVIDENCE","source":str(probe_path),"source_sha256":hashlib.sha256(probe_path.read_bytes()).hexdigest(),"native_source_sha256":probe.get("sourceSha256"),"source_date":probe.get("dateUtc"),"room":room}
(out/"bath4_room_probe_subset.json").write_text(json.dumps(subset,indent=2),encoding="utf-8")

def sample(value):
    if isinstance(value,list): return {"type":"list","count":len(value),"first_keys":list(value[0].keys()) if value and isinstance(value[0],dict) else None}
    if isinstance(value,dict): return {"type":"dict","count":len(value),"keys":list(value)[:20]}
    return {"type":type(value).__name__}

objects = baseline.get("objectStates",{})
matches=[]
for name,state in objects.items():
    if any(token in name for token in ("650110LF","6924110","6947110","T755110","BT062415","88798")):
        matches.append({"name":name,"keys":list(state),"parent":state.get("parent"),"properties":state.get("properties"),"worldBounds":state.get("worldBounds"),"bounds":state.get("bounds")})
summary = {
    "probe_keys":{k:sample(v) for k,v in probe.items()},
    "baseline_keys":{k:sample(v) for k,v in baseline.items()},
    "room_keys":{k:sample(v) for k,v in room.items()},
    "surfaces":[{"object":s.get("object"),"bounds":s.get("worldBounds"),"polygons":len(s.get("polygons",[])),"keys":list(s)} for s in room.get("surfaces",[])],
    "matched_object_count":len(matches),"matched_object_samples":matches[:8]
}
(out/"bath4_probe_schema_summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
print(json.dumps(summary,indent=2))

