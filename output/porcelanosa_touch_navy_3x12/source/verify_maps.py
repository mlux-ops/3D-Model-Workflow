"""Independent check of the Touch Navy maps and model pattern. Re-derives every gate
from the PNG bytes on disk (own 16-bit decoder) and the .pat text; writes
source/map_validation.json and exits non-zero on any failure.

Run from the product folder: C:/Python314/python.exe -P source/verify_maps.py
"""
import json
import os
import struct
import sys
import zlib

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PX_PER_MM = 4
MOD = (82.0, 302.0)      # vertical stack: module width 82, height 302 (mm)
N = (12, 6)              # pieces across, rows
NAMES = ["TouchNavy_Flat", "TouchNavy_Textured"]


def read_png16(path):
    with open(path, "rb") as f:
        b = f.read()
    assert b[:8] == b"\x89PNG\r\n\x1a\n"
    pos, idat, hdr = 8, b"", None
    while pos < len(b):
        n = struct.unpack(">I", b[pos:pos + 4])[0]
        tag = b[pos + 4:pos + 8]
        data = b[pos + 8:pos + 8 + n]
        if tag == b"IHDR":
            hdr = struct.unpack(">IIBBBBB", data)
        elif tag == b"IDAT":
            idat += data
        pos += 12 + n
    w, h, depth, ctype = hdr[:4]
    ch = {0: 1, 2: 3}[ctype]
    raw = zlib.decompress(idat)
    stride = w * ch * 2
    rows = []
    prev = np.zeros(stride, np.int64)
    bpp = ch * 2
    for y in range(h):
        ft = raw[y * (stride + 1)]
        line = np.frombuffer(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)], np.uint8).astype(np.int64)
        if ft != 0:
            raise RuntimeError("unexpected PNG filter %d (writer uses filter 0)" % ft)
        rows.append(line)
    a = np.array(rows, np.uint8).reshape(h, w * ch * 2)
    a = a.view(">u2").reshape(h, w, ch) if ch > 1 else a.view(">u2").reshape(h, w)
    return {"w": w, "h": h, "depth": depth, "ctype": ctype}, a.astype(np.float64) / 65535.0


def seam(a):
    """Step across the wrap compared with the steps at the structurally identical interior
    lines (every module boundary j*Wm, j*Hm). The texture is random per piece, so a single
    comparison line is noisy; the wrap must not stand out from the whole set."""
    Wm, Hm = int(MOD[0] * PX_PER_MM), int(MOD[1] * PX_PER_MM)
    cx = float(np.abs(a[:, 0] - a[:, -1]).mean())
    ix = [float(np.abs(a[:, j * Wm] - a[:, j * Wm - 1]).mean()) for j in range(1, N[0])]
    cy = float(np.abs(a[0] - a[-1]).mean())
    iy = [float(np.abs(a[j * Hm] - a[j * Hm - 1]).mean()) for j in range(1, N[1])]
    allx = np.abs(np.diff(a, axis=1)).mean(0)
    ally = np.abs(np.diff(a, axis=0)).mean(1)
    return {"wrap_x": cx, "inner_x_min_max": [min(ix), max(ix)], "wrap_y": cy, "inner_y_min_max": [min(iy), max(iy)],
            "pass": (cx <= 1.25 * max(ix) or cx <= np.percentile(allx, 99.9))
            and (cy <= 1.25 * max(iy) or cy <= np.percentile(ally, 99.9))}


def main():
    out = {"maps": {}, "pattern": {}}
    gates = {}
    W, H = int(N[0] * MOD[0] * PX_PER_MM), int(N[1] * MOD[1] * PX_PER_MM)
    for n in NAMES:
        rec = {}
        col = np.asarray(Image.open(os.path.join(ROOT, "textures", n + "_Color.png")))
        hb, bump = read_png16(os.path.join(ROOT, "textures", n + "_Bump16.png"))
        hn, nrm = read_png16(os.path.join(ROOT, "textures", n + "_Normal16_OpenGL.png"))
        rec["color_mode"] = [list(col.shape), str(col.dtype)]
        rec["bump_header"], rec["normal_header"] = hb, hn
        gates[n + ":color_8bit_rgb"] = col.dtype == np.uint8 and col.ndim == 3 and col.shape[2] == 3
        gates[n + ":bump_16bit_grey"] = hb["depth"] == 16 and hb["ctype"] == 0
        gates[n + ":normal_16bit_rgb"] = hn["depth"] == 16 and hn["ctype"] == 2
        gates[n + ":size_whole_modules"] = col.shape[:2] == (H, W) == bump.shape == nrm.shape[:2]
        v = nrm * 2 - 1
        ln = np.sqrt((v ** 2).sum(-1))
        rec["normal_length_minmax"] = [float(ln.min()), float(ln.max())]
        gates[n + ":normal_unit"] = abs(ln.min() - 1) < 0.002 and abs(ln.max() - 1) < 0.002
        # sign check against the bump: OpenGL red ~ -dh/dx, green ~ +dh/drow (image rows go down)
        dx = np.roll(bump, -1, 1) - np.roll(bump, 1, 1)
        dr = np.roll(bump, -1, 0) - np.roll(bump, 1, 0)
        m = (np.abs(dx) > 1e-3)
        rec["corr_red_vs_minus_dhdx"] = float(np.corrcoef(v[..., 0][m], -dx[m])[0, 1])
        m = (np.abs(dr) > 1e-3)
        rec["corr_green_vs_plus_dhdrow"] = float(np.corrcoef(v[..., 1][m], dr[m])[0, 1])
        gates[n + ":normal_signs_opengl"] = rec["corr_red_vs_minus_dhdx"] > 0.8 and rec["corr_green_vs_plus_dhdrow"] > 0.8
        rec["seam"] = {"color": seam(col.mean(-1).astype(float) / 255), "bump": seam(bump),
                       "normal_r": seam(v[..., 0]), "normal_g": seam(v[..., 1])}
        for k, s in rec["seam"].items():
            gates[n + ":wrap_" + k] = s["pass"]
        # joint registration: joint centreline rows (multiples of 82 mm) are the lowest bump rows
        Hm = int(MOD[1] * PX_PER_MM)
        rowmean = bump.mean(1)
        joint_rows = rowmean[::Hm]
        rec["joint_row_mean_vs_face"] = [float(joint_rows.mean()), float(np.median(rowmean))]
        gates[n + ":joints_on_module_lines"] = joint_rows.mean() < np.percentile(rowmean, 5)
        out["maps"][n] = rec
    # the two colour maps' joints coincide (same layout, so one pattern serves both)
    b0 = read_png16(os.path.join(ROOT, "textures", NAMES[0] + "_Bump16.png"))[1] < 0.12
    b1 = read_png16(os.path.join(ROOT, "textures", NAMES[1] + "_Bump16.png"))[1] < 0.12
    inter = (b0 & b1).sum() / max(1, (b0 | b1).sum())
    out["joint_mask_iou_flat_vs_textured"] = float(inter)
    # joints follow the same module lines; edges wander +-0.2 mm independently per material,
    # so the masks are not identical pixel for pixel. Centreline rows must be joint in both.
    Hm = int(MOD[1] * PX_PER_MM)
    gates["joint_layout_same_module_lines"] = inter > 0.75 and bool(b0[::Hm].mean() > 0.9 and b1[::Hm].mean() > 0.9)
    # pattern file
    pat = open(os.path.join(ROOT, "pattern", "TouchNavy_80x300_VerticalStack.pat"), encoding="ascii").read().splitlines()
    gates["pat_units_mm"] = pat[0].strip().upper() == ";%UNITS=MM"
    gates["pat_type_model"] = any(l.strip().upper() == ";%TYPE=MODEL" for l in pat)
    lines = [[float(x) for x in l.split(",")] for l in pat if l and l[0].isdigit()]
    out["pattern"]["grids"] = lines
    gates["pat_horizontal_joints_302mm"] = lines[0][:5] == [0, 0, 0, 0, MOD[1]]
    gates["pat_vertical_joints_82mm"] = lines[1] == [90, 0, 0, 0, MOD[0]]
    # stack bond in the maps: vertical joint centreline columns (multiples of 302 mm) are joint in every course
    Wm = int(MOD[0] * PX_PER_MM)
    gates["maps_stack_bond_vertical_joints"] = bool(b0[:, ::Wm].mean() > 0.9 and b1[:, ::Wm].mean() > 0.9)
    out["sample_size_mm"] = [N[0] * MOD[0], N[1] * MOD[1]]
    out["gates"] = gates
    out["pass"] = all(gates.values())
    with open(os.path.join(HERE, "map_validation.json"), "w", newline="\n") as f:
        json.dump(out, f, indent=1, default=str)
    bad = [k for k, ok in gates.items() if not ok]
    print("PASS" if not bad else "FAIL " + ", ".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
