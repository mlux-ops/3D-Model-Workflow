"""Read-only 1525 / 1533 checkpoint checks; writes a receipt only in acceptance/."""
import hashlib
import json
import struct
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[3]
N = DOCS / "review/phase20/nearby_detail/neighbours"
S = HERE.parent / "ue_snapshot_20261115.json"


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def check(condition, text, evidence, state_ok="PASS"):
    return {"status": state_ok if condition else "FAIL", "finding": text,
            "evidence": str(evidence)}


def actor(actors, name):
    rows = [x for x in actors if x.get("label") == name]
    if len(rows) != 1:
        return None
    return rows[0]


def active(a):
    return bool(a and not a.get("editor_hidden", False)
                and any(c.get("visible") for c in a.get("components", [])))


def png_receipt(path):
    with path.open("rb") as stream:
        header = stream.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        return {"valid": False}
    width, height = struct.unpack(">II", header[16:24])
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for part in iter(lambda: stream.read(1048576), b""):
            h.update(part)
    return {"valid": True, "width": width, "height": height,
            "sha256": h.hexdigest(), "bytes": path.stat().st_size}


def main():
    j = load(S)
    actors = j["actors"]
    rows = []
    expected = {
        "R15_PART_opaque_xm05_yp01_part01": ("SM_Neighbour1533_opaque", 4),
        "R15_PART_glass_xm05_yp01_part01": ("SM_Neighbour1533_glass", None),
        "R15_PART_opaque_xm04_yp01_part01": ("SM_R15fit_opaque_xm04_yp01_part01", None),
        "R15_PART_glass_xm04_yp01_part01": ("SM_R15fit_glass_xm04_yp01_part01", None),
        "Neighbour1525_RoofFeatures": ("SM_Neighbour1525_RoofFeatures", None),
    }
    for name, (mesh, roof_slot) in expected.items():
        a = actor(actors, name)
        c = a["components"][0] if a and len(a.get("components", [])) == 1 else None
        ok = bool(c and active(a) and c.get("mesh", "").split(".")[-1] == mesh)
        if roof_slot is not None:
            ok = ok and len(c["materials"]) > roof_slot and c["materials"][roof_slot].split(".")[-1] == "MI_Neighbour1533_Roof"
        rows.append({"id": name, **check(ok, "Correct copied native mesh, effective visibility, roof material slot where applicable", S)})
    for name in ("P17Z_780226", "P17Z_781632", "SB_780226", "SB_781632"):
        a = actor(actors, name)
        rows.append({"id": "hidden_" + name, **check(a is not None and not active(a), "Legacy source suppressed at component visibility layer", S)})
    for fn in ("refit_opaque.json", "refit_glass.json"):
        x = load(N / fn)
        ok = x.get("saved") is True and x.get("source_unchanged") is True and x.get("xy_unchanged") is True and x.get("roof_target_cm") == 1364.14
        rows.append({"id": fn, **check(ok, "Copied asset receipt: XY, original source unchanged, saved, refit roof target", N / fn)})
    x = load(N / "south_roof_features.json")
    rows.append({"id": "south_features", **check(x.get("triangles") == 32 and x.get("main_gable_changed") is False and x.get("saved") is True, "Saved measured additions, original main gable unchanged", N / "south_roof_features.json")})
    image_names = [
        "1525_street_realtime.0000.png",
        "1525_lot_side_full_realtime.0000.png",
        "1525_roof_clear_realtime.0000.png",
        "south_features_review/1525_roof_features_realtime.0000.png",
        "1533_street_realtime.0000.png",
        "1533_lot_side_full_realtime.0000.png",
        "refit_review/1533_roofXY_neutral_realtime.0000.png",
        "refit_review/1533_roofXY_grazing_realtime.0000.png",
    ]
    images = {}
    for name in image_names:
        p = N / name
        images[name] = png_receipt(p) if p.exists() else {"valid": False}
        data = images[name]
        rows.append({"id": "image_" + name, **check(data.get("valid") and (data.get("width"), data.get("height")) == (1920,1080), "Archived native 1080p PNG is intact; presence is not visual judgement", p)})
    outcome = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "snapshot_utc": j.get("utc"),
        "baseline_only": True,
        "checks": rows,
        "images": images,
        "summary": {state: sum(x["status"] == state for x in rows) for state in ("PASS", "FAIL")},
        "outstanding": [
            "Original screenshot visual assessment unavailable via connector transport; previous native reviewers flagged first views as cropped/occluded and corrected views exist",
            "Per-face mesh heights, XY surveyed wall control, 1525 gable & measured additions and 1533 roof tops not provided by actor list",
            "Native material texture bindings, actual color bitmap, source rights and non-repetition require export plus visual review",
            "Current atlas source may justify no change; preserve model if already within measured tolerance and source identity"],
    }
    target = HERE / "neighbor_baseline_receipt.json"
    target.write_text(json.dumps(outcome, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(target), "summary": outcome["summary"],
                      "images": len(images)}, indent=2))


if __name__ == "__main__":
    main()
