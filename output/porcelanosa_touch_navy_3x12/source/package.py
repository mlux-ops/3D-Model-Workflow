"""Build the Touch Navy maps + model-pattern package from an explicit allow-list, then
re-open it and verify CRC, entry list and per-file SHA-256 against disk.

Run from the product folder: C:/Python314/python.exe -P source/package.py
"""
import hashlib
import json
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ZIP_NAME = "Porcelanosa_Touch_Navy_3x12_VerticalStack_Maps_Patterns_R2025.zip"

ALLOW = [  # (source relative to ROOT, path inside the zip)
    ("DELIVERY_NOTES.md", "README.md"),
    ("README.md", "TECHNICAL_NOTES.md"),
    ("SOURCE_SELECTION.md", "SOURCE_SELECTION.md"),
    ("pattern/TouchNavy_80x300_VerticalStack.pat", "pattern/TouchNavy_80x300_VerticalStack.pat"),
]
for kind in ("Flat", "Textured"):
    for m in ("Color", "Bump16", "Normal16_OpenGL"):
        f = "TouchNavy_%s_%s.png" % (kind, m)
        ALLOW.append(("textures/" + f, "textures/" + f))
for f in ("map_validation.json", "revit_validation.json", "build_report.json", "piece_measurements.json"):
    ALLOW.append(("source/" + f, "qa_evidence/" + f))
for f in ("_PREVIEW_TouchNavy_Flat_room_3x3.jpg", "_PREVIEW_TouchNavy_Textured_room_3x3.jpg",
          "_PREVIEW_piece_vertical_lines_grazing.jpg", "_PREVIEW_piece_grid_grazing.jpg",
          "_PREVIEW_piece_dots_grazing.jpg", "_PREVIEW_piece_diagonal_strokes_grazing.jpg"):
    ALLOW.append(("source/" + f, "qa_evidence/" + f))
for f in ("close flat_generic", "close textured_generic", "close textured_pbr", "full textured_generic"):
    ALLOW.append(("qa/grazing - 3D View - %s.png" % f, "qa_evidence/revit_realistic_%s.png" % f.replace(" ", "_")))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    out = os.path.join(ROOT, ZIP_NAME)
    if not out.startswith(ROOT + os.sep):
        raise RuntimeError("bad output path")
    tmp = out + ".partial"
    manifest = []
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=6, allowZip64=True) as z:
        for src, arc in ALLOW:
            p = os.path.join(ROOT, src)
            if not os.path.isfile(p):
                raise FileNotFoundError(p)
            z.write(p, arc)
            manifest.append({"path": arc, "bytes": os.path.getsize(p), "sha256": sha(p)})
    with zipfile.ZipFile(tmp) as z:
        bad = z.testzip()
        if bad:
            raise RuntimeError("CRC failure: " + bad)
        names = z.namelist()
        if names != [m["path"] for m in manifest]:
            raise RuntimeError("entry list mismatch")
        for m in manifest:
            h = hashlib.sha256()
            with z.open(m["path"]) as fh:
                for chunk in iter(lambda: fh.read(1 << 20), b""):
                    h.update(chunk)
            if h.hexdigest() != m["sha256"]:
                raise RuntimeError("hash mismatch " + m["path"])
    os.replace(tmp, out)
    rec = {"zip": ZIP_NAME, "bytes": os.path.getsize(out), "sha256": sha(out), "entries": len(manifest),
           "testzip": "clean", "manifest": manifest}
    with open(os.path.join(HERE, "package_manifest.json"), "w", newline="\n") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({k: v for k, v in rec.items() if k != "manifest"}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
