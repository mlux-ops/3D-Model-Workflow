"""Revit MODEL fill patterns (.pat) for the tiles mapped on 2026-11-13, plus an independent check
that every pattern line lands on the grout of the delivered bump map and every grout joint in
the map lies on a pattern line.

Convention (same as output/porcelanosa_vendome_nature_47x47): one line family per direction at
the joint centres; pattern origin = the texture maps' top-left corner, which is a joint-centre
crossing in every map, so the pattern and the textures line up when both origins coincide.
"""
import json
import os
import struct
import sys
import zlib

import numpy as np

RUN_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.dirname(RUN_DIR)

PATTERNS = [
    {
        "file": "Riad_Turron_Honed_24x24_Model.pat",
        "units": "INCH",
        "name": "Riad Turron Honed 24x24 - Stack, 23-15/16in tile + 1/16in joint = 24in grid",
        "comment": "Riad Tile Turron 24x24 Venezia Terrazzo honed (RD-TRZ-C10-24); joint 1/16 in assumed",
        "spacing": 24.0,
        "bump": os.path.join(OUT, "riad_turron_honed_24x24", "textures", "Riad_Turron_Honed_24x24_Bump16.png"),
        "px_per_unit": 64.0,
        "half_joint_px": 2.0,
    },
    {
        "file": "Medina_Fes_16x16_Model.pat",
        "units": "MM",
        "name": "Medina Fes 16x16 - Stack, 160mm tile + 2mm joint = 162mm grid",
        "comment": "L'Antic Colonial Medina Fes (100365178); tile 160 mm per tech sheet, joint 2 mm assumed",
        "spacing": 162.0,
        "bump": os.path.join(OUT, "porcelanosa_medina_fes_ifrane_6x6", "textures", "Medina_Bump16.png"),
        "px_per_unit": 2.0,
        "half_joint_px": 2.0,
    },
    {
        "file": "Medina_Ifrane_16x16_Model.pat",
        "units": "MM",
        "name": "Medina Ifrane 16x16 - Stack, 160mm tile + 2mm joint = 162mm grid",
        "comment": "L'Antic Colonial Medina Ifrane (100365179); tile 160 mm per tech sheet, joint 2 mm assumed",
        "spacing": 162.0,
        "bump": os.path.join(OUT, "porcelanosa_medina_fes_ifrane_6x6", "textures", "Medina_Bump16.png"),
        "px_per_unit": 2.0,
        "half_joint_px": 2.0,
    },
]


def out_path(*parts):
    p = os.path.abspath(os.path.join(RUN_DIR, *parts))
    if not p.startswith(RUN_DIR + os.sep):
        raise RuntimeError("write outside run dir refused: " + p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def fmt(v):
    return ("%.6f" % v).rstrip("0").rstrip(".")


def write_pat(p):
    s = p["spacing"]
    lines = [
        ";%UNITS=" + p["units"],
        ";%VERSION=3.0",
        ";; " + p["comment"] + ". Generated 2026-11-13 by output/revit_tile_patterns/source/make_patterns.py",
        ";; origin = texture maps' top-left corner (joint-centre crossing); lines on joint centres",
        "*" + p["name"],
        ";%TYPE=MODEL",
        "0, 0, 0, 0, " + fmt(s),
        "90, 0, 0, 0, " + fmt(s),
        "",
    ]
    path = out_path(p["file"])
    with open(path, "w", encoding="ascii", newline="\r\n") as f:
        f.write("\n".join(lines))
    return path


def parse_pat(path):
    """Independent re-read of the written file: header, pattern names, line families."""
    txt = open(path, "rb").read().decode("ascii")
    rows = [r.strip() for r in txt.splitlines()]
    units = [r for r in rows if r.upper().startswith(";%UNITS=")]
    names, fams, types = [], [], []
    for i, r in enumerate(rows):
        if r.startswith("*"):
            names.append(r[1:].split(",")[0])
            types.append(rows[i + 1] if i + 1 < len(rows) else "")
        elif r and not r.startswith(";"):
            fams.append([float(x) for x in r.split(",")])
    return {"units": units, "names": names, "type_lines": types, "families": fams,
            "crlf": b"\r\n" in open(path, "rb").read(), "ascii": all(b < 128 for b in open(path, "rb").read())}


def read_png16_grey(path):
    data = open(path, "rb").read()
    pos, idat, hdr = 8, b"", None
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        tag = data[pos + 4:pos + 8]
        if tag == b"IHDR":
            hdr = struct.unpack(">IIBBBBB", data[pos + 8:pos + 8 + ln])
        elif tag == b"IDAT":
            idat += data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
    w, h, depth, ctype = hdr[:4]
    assert depth == 16 and ctype == 0
    rows = np.frombuffer(zlib.decompress(idat), np.uint8).reshape(h, w * 2 + 1)
    assert np.all(rows[:, 0] == 0)
    return rows[:, 1:].copy().view(">u2").reshape(h, w).astype(np.float64) / 65535.0


def check_alignment(p, bump):
    h, w = bump.shape
    step = p["spacing"] * p["px_per_unit"]
    res = {"image_px": [w, h], "spacing_px": step}
    res["image_is_whole_modules"] = bool(abs(w / step - round(w / step)) < 1e-9 and abs(h / step - round(h / step)) < 1e-9)
    grout = bump < 0.12                                  # grout floor; tile faces sit far above (README relief tables)
    # 1) every pattern line pixel pair (k*step-1, k*step) is grout along its whole length
    on = []
    for k in range(int(round(w / step))):
        x = int(round(k * step))
        on.append(float((grout[:, x % w] & grout[:, (x - 1) % w]).mean()))
    onr = []
    for k in range(int(round(h / step))):
        y = int(round(k * step))
        onr.append(float((grout[y % h, :] & grout[(y - 1) % h, :]).mean()))
    res["vertical_lines_on_grout_min_fraction"] = min(on)
    res["horizontal_lines_on_grout_min_fraction"] = min(onr)
    # 2) every grout joint column/row in the map is within the half joint of a pattern line
    colg = grout.mean(0) > 0.9
    rowg = grout.mean(1) > 0.9
    def dist_to_line(i):
        r = (i + 0.5) % step
        return min(r, step - r)
    far_c = [int(i) for i in np.where(colg)[0] if dist_to_line(i) > p["half_joint_px"] + 0.5]
    far_r = [int(i) for i in np.where(rowg)[0] if dist_to_line(i) > p["half_joint_px"] + 0.5]
    res["joint_columns_found"] = int(colg.sum())
    res["joint_rows_found"] = int(rowg.sum())
    res["joint_columns_off_pattern"] = far_c[:10]
    res["joint_rows_off_pattern"] = far_r[:10]
    res["pass"] = bool(res["image_is_whole_modules"] and min(on) > 0.99 and min(onr) > 0.99
                       and not far_c and not far_r and colg.sum() > 0 and rowg.sum() > 0)
    return res


def main():
    report = {"patterns": []}
    cache = {}
    for p in PATTERNS:
        path = write_pat(p)
        parsed = parse_pat(path)
        entry = {"file": os.path.relpath(path, OUT), "parsed": parsed}
        entry["format_ok"] = (parsed["units"] == [";%UNITS=" + p["units"]] and len(parsed["names"]) == 1
                              and parsed["type_lines"] == [";%TYPE=MODEL"]
                              and parsed["families"] == [[0.0, 0.0, 0.0, 0.0, p["spacing"]], [90.0, 0.0, 0.0, 0.0, p["spacing"]]]
                              and parsed["crlf"] and parsed["ascii"])
        if p["bump"] not in cache:
            cache[p["bump"]] = read_png16_grey(p["bump"])
        entry["alignment"] = check_alignment(p, cache[p["bump"]])
        entry["bump"] = os.path.relpath(p["bump"], OUT)
        entry["pass"] = entry["format_ok"] and entry["alignment"]["pass"]
        report["patterns"].append(entry)
    report["pass"] = all(e["pass"] for e in report["patterns"])
    with open(out_path("source", "pattern_check.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(report, f, indent=1)
    for e in report["patterns"]:
        a = e["alignment"]
        print(e["file"], "format", e["format_ok"], "| lines on grout", a["vertical_lines_on_grout_min_fraction"],
              a["horizontal_lines_on_grout_min_fraction"], "| joints found", a["joint_columns_found"], a["joint_rows_found"],
              "off-pattern", a["joint_columns_off_pattern"], a["joint_rows_off_pattern"], "| pass", e["pass"])
    if not report["pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
