"""Combine independent Revit + legacy PH source allowlists; produce reversible plan.

No native application access. Writes only assigned Phase21 analysis directory.
"""
import csv
import hashlib
import json
from pathlib import Path
from collections import Counter

HERE=Path(__file__).resolve().parent
REVIT_ALLOW=HERE/"EXACT_LOOSE_FURNITURE_HIDE_ALLOWLIST_R01.csv"
REVIT_HOLD=HERE/"AMBIGUOUS_ITEMS_HOLD_R01.csv"
PH=HERE/"PH_LEGACY_PLACEHOLDER_CLASSIFICATION_R01.csv"
SUMMARY=HERE/"REMOVAL_AUDIT_SUMMARY_R01.json"

def rows(path):
    with path.open("r",encoding="utf-8",newline="") as f:
        return list(csv.DictReader(f))
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def csvwrite(path, entries, cols):
    with path.open("w",encoding="utf-8",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=cols)
        writer.writeheader()
        writer.writerows(entries)

source=json.loads(SUMMARY.read_text(encoding="utf-8"))
revit_allow=rows(REVIT_ALLOW)
revit_hold=rows(REVIT_HOLD)
ph=rows(PH)
ph_allow=[r for r in ph if r["status"]=="ALLOW"]
ph_hold=[r for r in ph if r["status"]=="HOLD"]
allow=sorted(revit_allow+ph_allow,key=lambda x:(x["source_unit"],x["source_floor"],x["actor_path"]))
hold=sorted(revit_hold+ph_hold,key=lambda x:(x["source_unit"],x["source_floor"],x["actor_path"]))
assert len(revit_allow)==153 and len(ph_allow)==42 and len(allow)==195
assert len(revit_hold)==19 and len(ph_hold)==39 and len(hold)==58
assert len({r["actor_path"] for r in allow+hold})==253
assert all(r["actor_class"]=="StaticMeshActor" for r in allow)
assert all(r["source_components_visible"]=="true" or all(v=="true" for v in r["source_components_visible"].split("|")) for r in allow)
assert all(r["source_editor_hidden"]=="false" for r in allow)
assert all(r["owning_level"].startswith("/Game/Wieland1529/Interiors/Levels/L_W1529_") for r in allow)
assert all(r["source_component_count"] and int(r["source_component_count"])>=1 for r in allow)
assert all(not any(word in r["actor_label"] for word in ("Lighting_Fixtures_","Plumbing_Fixtures_","Doors_","Casework_VT26","Walls_")) for r in allow)

headers=list(allow[0])
csvwrite(HERE/"SAFE_REVERSIBLE_HIDE_ALLOWLIST_ALL_R01.csv",allow,headers)
csvwrite(HERE/"AMBIGUOUS_HOLD_ALL_R01.csv",hold,headers)

def set_state(row):
    return {
        "actor_path":row["actor_path"],
        "actor_label":row["actor_label"],
        "actor_class":row["actor_class"],
        "owning_level":row["owning_level"],
        "source_category":row["source_category"],
        "source_family":row["source_family"],
        "source_revit_id":row["source_revit_id"],
        "source_unit":row["source_unit"],
        "source_floor":row["source_floor"],
        "actor_location_cm":[float(row["actor_location_x_cm"]),float(row["actor_location_y_cm"]),float(row["actor_location_z_cm"])],
        "saved_editor_hidden":False,
        "saved_components":[
            {"component_name":n,"exact_mesh_asset":m,"saved_visible":(v=="true")}
            for n,m,v in zip(row["source_component_names"].split("|"),row["source_mesh_paths"].split("|"),row["source_components_visible"].split("|"))
        ],
        "proposed_method":"static_mesh_component.set_visibility(False, True) after complete native before-state capture; no actor destruction or mesh reimport",
        "restore_method":"restore each named component's independently captured live visibility value from prehide immutable receipt",
        "reason":row["reason_code"],
        "baseline_snapshot_sha256":row["source_snapshot_sha256"],
    }

manifest={
    "schema":"W1529.Phase21.ExistingLooseFurnitureReversibleHide.v1",
    "status":"OFFLINE_PREPARED_ONLY_HOLD_NATIVE_PREHIDE_READBACK_AND_B_STYLE_CAPTURE",
    "master_level":"/Game/Wieland1529/L_Site_M4",
    "strict_original_actor_count_from_snapshot":source["snapshot_actors_all_levels"],
    "snapshot_sha256":source["source_snapshot_sha256"],
    "metadata_sha256":source["source_metadata_sha256"],
    "revit_loose_actor_count":len(revit_allow),
    "generated_legacy_loose_actor_count":len(ph_allow),
    "total_exact_actor_allowlist":len(allow),
    "metadata_and_legacy_holds":len(hold),
    "immediate_prerequisite":"prime captures style reference of Triplex B living/kitchen before hiding any B furniture, excludes basement from style authority",
    "no_unit_exemptions":True,
    "loose_items_in_B_must_also_be_hidden_after_snapshot":True,
    "source_asset_edit_authorized":False,
    "reversible_component_visibility_only":True,
    "all_nonlisted_actors_untouched":True,
    "do_not_disable_whole_level_or_rename_delete_assets":True,
    "before_live_action_requirements":[
        "verify target master map and source interior levels loaded",
        "resolve each exact path to a single current StaticMeshActor",
        "verify label, owning level, class, static mesh component count, each component name, mesh asset, location within 0.5 cm of source baseline",
        "capture per-component current visibility, actor editor hidden and hidden-in-game properties before any mutation",
        "require all 195 baseline source identities intact before any batch; unexpected new/different loose objects trigger HOLD",
        "persist immutable prehide actor-component state and count, hash/receipt separately for each named level",
        "hide only the 195 explicitly approved actors and validate visibility readback, never blindly use category/family filters in live scene",
        "if any operation fails, restore that actor's original component visibility and record a hold",
        "save only the four positively affected L_W1529_NorthPenthouse, SouthPenthouse, NorthTriplex, SouthTriplex interior levels after source-checked batch and B style snapshot",
    ],
    "reversal_requirements":[
        "validate each actor exact path, owning level and mesh identity against its prehide backup",
        "restore each mesh component's original per-component visibility, preserving untouched actors",
        "verify restored state and named-save only the affected original interior levels",
        "never assume historical saved visibility is equal to live prehide state",
    ],
    "style_reference_b_unit_to_capture":"Triplex B living and kitchen only; preserve photographic viewpoints and source IDs before removal. Basement furnishings excluded from style precedent.",
    "allow_by_unit":dict(Counter(r["source_unit"] for r in allow)),
    "allow_by_unit_floor":dict(Counter(r["source_unit"]+" | "+r["source_floor"] for r in allow)),
    "allow_by_reason":dict(Counter(r["reason_code"] for r in allow)),
    "hold_by_reason":dict(Counter(r["reason_code"] for r in hold)),
    "source_csv_sha256":{
        p.name:digest(p) for p in (REVIT_ALLOW,REVIT_HOLD,PH,SUMMARY)
    },
    "allow_actors":[set_state(r) for r in allow],
    "hold_actors":[{"actor_path":r["actor_path"],"actor_label":r["actor_label"],
                    "source_category":r["source_category"],"source_family":r["source_family"],
                    "reason":r["reason_code"],"description":r["explanation"],
                    "unit":r["source_unit"],"floor":r["source_floor"]} for r in hold],
}
(HERE/"REVERSIBLE_HIDE_PREHIDE_BASELINE_R01.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
print(json.dumps({"schema":manifest["schema"],"allow":len(allow),
                  "hold":len(hold),"unit_counts":manifest["allow_by_unit"],
                  "unit_floor_counts":manifest["allow_by_unit_floor"],
                  "reason_counts":manifest["allow_by_reason"],
                  "manifest_sha256":digest(HERE/"REVERSIBLE_HIDE_PREHIDE_BASELINE_R01.json"),
                  "output_dir":str(HERE)},indent=2))
