"""Crop the 8 unique Touch Navy pieces from the store swatch and measure their texture.

The store swatch (references/100333142_T.jpg, 1920x1440) holds a 1296 px square wall
that is one 4-row block repeated twice vertically (offset 648 px, mean abs diff 1.5/255
= JPEG noise). Rows are 162 px; even rows have joints at x=0 and 648, odd rows at 324
and 972 (the piece across x=972..1296 + 0..324 wraps). That gives 8 unique pieces.

The swatch module is 4:1 (nominal 3x12 in) but the real piece is 80 x 300 mm, so the
render is squashed. Each crop is mapped onto the real 80 x 300 mm face with separate
x and y scales before any pitch or angle is measured.

Run: C:/Python314/python.exe -I source/extract_tiles.py   (from the product folder)
"""
import json
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "references", "100333142_T.jpg")

SQ_Y0, SQ_X0, SQ = 72, 312, 1296      # swatch square, measured from the background
ROW = 162                               # px per course in the swatch
TILE_PX = 648                           # px per piece length in the swatch
EDGE = 10                               # px trimmed inside each joint (rounded edge + joint)
TILE_MM = (300.0, 80.0)                 # actual face, tech sheet 11 13/16 x 3 19/128 in
MM_PER_PX_OUT = 0.25                    # resampled crops: 4 px/mm

# Classification by eye from the high-pass contact sheet (_REVIEW_unique_pieces_highpass.jpg,
# pieces in the order below). r0b and r2a are the SAME diagonal-strokes face placed twice
# in the render, so the swatch shows 7 distinct faces: 2 flat, 2 vertical-lines, 1 grid,
# 1 dots, 1 diagonal-strokes.
LABELS = {
    "r0a": "flat", "r0b": "diagonal_strokes",
    "r1a": "vertical_lines", "r1b": "grid",
    "r2a": "diagonal_strokes", "r2b": "dots",
    "r3a": "flat", "r3b": "vertical_lines",
}


def out_path(*parts):
    p = os.path.abspath(os.path.join(ROOT, *parts))
    if not p.startswith(ROOT + os.sep):
        raise RuntimeError("write outside product folder: " + p)
    return p


def crops(img):
    sq = img[SQ_Y0:SQ_Y0 + SQ, SQ_X0:SQ_X0 + SQ]
    out = {}
    for r in range(4):
        band = sq[r * ROW:(r + 1) * ROW]
        if r % 2 == 1:                     # odd rows: roll so a joint sits at x=0
            band = np.roll(band, -(TILE_PX // 2), axis=1)
        for k, name in enumerate("ab"):
            t = band[EDGE:ROW - EDGE, k * TILE_PX + EDGE:(k + 1) * TILE_PX - EDGE]
            out["r%d%s" % (r, name)] = t
    return out


def to_mm_grid(t):
    """Resample a crop so 1 px = MM_PER_PX_OUT mm on the real face."""
    h, w = t.shape[:2]
    face_px = (ROW, TILE_PX)
    mm_w = TILE_MM[0] * w / face_px[1]
    mm_h = TILE_MM[1] * h / face_px[0]
    W = int(round(mm_w / MM_PER_PX_OUT))
    H = int(round(mm_h / MM_PER_PX_OUT))
    im = Image.fromarray(np.clip(t, 0, 255).astype(np.uint8))
    return np.asarray(im.resize((W, H), Image.LANCZOS)).astype(float)


def spectrum_peaks(L, n=4):
    hp = L - nd.gaussian_filter(L, 12)
    hp = hp * np.outer(np.hanning(hp.shape[0]), np.hanning(hp.shape[1]))
    F = np.abs(np.fft.fftshift(np.fft.fft2(hp)))
    H, W = F.shape
    cy, cx = H // 2, W // 2
    yy, xx = np.mgrid[0:H, 0:W]
    fy = (yy - cy) / (H * MM_PER_PX_OUT)    # cycles per mm
    fx = (xx - cx) / (W * MM_PER_PX_OUT)
    fr = np.hypot(fx, fy)
    F[(fr < 1 / 12.0) | (fr > 1 / 0.6)] = 0  # keep periods 0.6..12 mm
    F[:, :cx] = 0                           # half plane (spectrum is symmetric)
    peaks = []
    Fm = nd.maximum_filter(F, size=9)
    cand = np.argwhere((F == Fm) & (F > 0))
    cand = sorted(cand, key=lambda p: -F[p[0], p[1]])
    for y, x in cand[:n]:
        f = fr[y, x]
        ang = np.degrees(np.arctan2(fy[y, x], fx[y, x]))   # direction of the wave vector
        peaks.append({"period_mm": round(1.0 / f, 3), "wavevector_deg": round(float(ang), 1),
                      "strength": round(float(F[y, x] / F.max()), 3)})
    return peaks


def main():
    img = np.asarray(Image.open(SRC).convert("RGB")).astype(float)
    sq = img[SQ_Y0:SQ_Y0 + SQ, SQ_X0:SQ_X0 + SQ]
    dup = float(np.abs(sq[:648] - sq[648:]).mean())
    report = {"source": "references/100333142_T.jpg", "duplicate_half_mean_abs_diff": round(dup, 3),
              "pieces": {}}
    tiles = crops(img)
    sheet = []
    for name, t in tiles.items():
        g = to_mm_grid(t)
        L = g.mean(2)
        hp = L - nd.gaussian_filter(L, 12)
        rgb_med = [float(np.median(g[..., c])) for c in range(3)]
        report["pieces"][name] = {
            "label": LABELS[name],
            "median_rgb": [round(v, 1) for v in rgb_med],
            "lum_p10_p90": [round(float(np.percentile(L, 10)), 1), round(float(np.percentile(L, 90)), 1)],
            "hp_rms": round(float(hp.std()), 3),
            "peaks": spectrum_peaks(L),
        }
        Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).save(out_path("source", "pieces", name + ".png"))
        e = np.clip(128 + hp * 10, 0, 255).astype(np.uint8)
        sheet.append((name, e))
    # review sheet: high-pass of every piece at real aspect, labelled order
    w = max(e.shape[1] for _, e in sheet)
    h = sum(e.shape[0] + 8 for _, e in sheet)
    canvas = np.full((h, w), 255, np.uint8)
    y = 0
    for _, e in sheet:
        canvas[y:y + e.shape[0], :e.shape[1]] = e
        y += e.shape[0] + 8
    Image.fromarray(canvas).save(out_path("source", "_REVIEW_unique_pieces_highpass.jpg"), quality=90)
    with open(out_path("source", "piece_measurements.json"), "w", newline="\n") as f:
        json.dump(report, f, indent=1)
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    os.makedirs(out_path("source", "pieces"), exist_ok=True)
    sys.exit(main())
