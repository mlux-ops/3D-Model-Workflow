"""Source-backed Phase21 bedroom furniture replacements, exact historic actor transforms only.

Replacement envelope centers reuse verified original source bed footprint after
old furniture is reversibly hidden in a duplicated Phase21 interior level.
No mirroring, model-fit guessing, or scene change.
"""
import json,hashlib,datetime,collections
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parent
SRC=json.loads((BASE/"R02_NATIVE_FURNITURE_ASSET_AND_BOUNDS_MANIFEST.json").read_text(encoding="utf-8-sig"))
ALLOW=json.loads((BASE/"existing_removal/REVERSIBLE_HIDE_PREHIDE_BASELINE_R01.json").read_text(encoding="utf-8-sig"))
assert len(ALLOW['allow_actors'])==195
allowed={a['actor_path']:a for a in ALLOW['allow_actors']}
items=[]
for a in SRC['actors']:
 if not (a['label'].startswith("Furniture_Bed") and a['actor_path'] in allowed):
  continue
 components=[c for c in a.get("components",[]) if "Bed" in (c.get("mesh") or "") and "/Interiors/Meshes/" in (c.get("mesh") or "")]
 if len(components)!=1:continue
 p=a['actor_path']
 owner=p.split("/Levels/")[-1].split(".")[0].replace("L_W1529_","")
 mesh=components[0]['mesh'].split(".")[0]
 x,y,z=a['location_cm']
 dims=[round(2*v,2) for v in a['bounds_extent_cm']]
 if not (120<dims[0]<320 and 100<dims[1]<310 and 30<dims[2]<120):continue
 items.append(dict(
 unit=owner,original_actor=p,
 source_label=a["label"],source_revit_unit=allowed[p]["source_unit"],
 target_interior_level="/Game/Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_"+owner+"_P21",
 source_level=p.split(".")[0],asset=mesh,
 original_location_xyz_cm=a["location_cm"],
 original_rotation_deg=a["rotation_deg"],
 original_scale=a["scale"],
 verified_source_box_cm=dims,
 placement_status="STAGED_SOURCE_FOOTPRINT_NOT_INSTALLED",
 original_actor_requires_hide=True,
 reason="Original bedroom bed envelope was already source modeled; reuse exact unit floor placement and different furnishing actor, no mirrored XY",
 ))
by_unit=dict(collections.Counter(x["unit"] for x in items))
out={"schema":"phase21.bedroom_replacements.v1",
  "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
  "source_R02_sha256":hashlib.sha256((BASE/"R02_NATIVE_FURNITURE_ASSET_AND_BOUNDS_MANIFEST.json").read_bytes()).hexdigest(),
  "source_allowlist_sha256":hashlib.sha256((BASE/"existing_removal/REVERSIBLE_HIDE_PREHIDE_BASELINE_R01.json").read_bytes()).hexdigest(),
  "unit_counts":by_unit,"bed_count":len(items),"placements":items,
  "new_UE_actors_installed":0,"scope_note":"Does not prove door clearance after furnishings change, recheck with native world geometry."}
p=HERE/"R01_BEDROOM_EXACT_FOOTPRINT_INSTALL_CANDIDATES.json"
if p.exists():raise RuntimeError("Output exists")
p.write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
print("STAGED",len(items),"source-exact bedroom bed replacements",by_unit)
