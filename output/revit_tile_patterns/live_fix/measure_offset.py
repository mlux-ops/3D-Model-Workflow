"""Measure pattern-line vs texture-joint offset in a MaterialFix temp_face_export.

Usage: python measure_offset.py <export.json> <x0> <y0> <x1> <y1>
ROI in image px must cover only Medina tiles. Pattern lines = thin dark neutral pixels; texture
joints = light neutral grout. Reports pitch and offset (texture joint minus pattern line) in inches.
"""
import json
import sys

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
PITCH_IN = 162 / 25.4


def peaks(profile, pitch_px):
    """Phase (0..pitch) of a periodic line set by fitting a comb: best circular mean of strong columns."""
    idx = np.arange(len(profile))
    w = np.clip(profile - np.median(profile), 0, None)
    ang = 2 * np.pi * idx / pitch_px
    c, s = (w * np.cos(ang)).sum(), (w * np.sin(ang)).sum()
    phase = (np.arctan2(s, c) % (2 * np.pi)) / (2 * np.pi) * pitch_px
    strength = np.hypot(c, s) / (w.sum() + 1e-9)
    return phase, strength


def main():
    meta = json.load(open(sys.argv[1]))
    x0, y0, x1, y1 = map(int, sys.argv[2:6])
    img = np.asarray(Image.open(meta["files"][-1]).convert("RGB")).astype(float)
    W = img.shape[1]
    cv = meta["crop_view_ft"]
    px_per_in = W / ((cv[2] - cv[0]) * 12)
    pitch = PITCH_IN * px_per_in
    roi = img[y0:y1, x0:x1]
    L = roi.mean(2)
    sat = roi.max(2) - roi.min(2)
    pat = ((L < 125) & (sat < 12)).astype(float)
    grout = ((L > 150) & (sat < 14)).astype(float)
    out = {"px_per_in": px_per_in, "pitch_px": pitch}
    for axis, name in ((0, "x"), (1, "y")):
        pp, ps = peaks(pat.mean(axis), pitch)
        gp, gs = peaks(grout.mean(axis), pitch)
        d = (gp - pp + pitch / 2) % pitch - pitch / 2
        out[name] = {"pattern_phase_px": round(pp, 2), "pattern_strength": round(ps, 3),
                     "joint_phase_px": round(gp, 2), "joint_strength": round(gs, 3),
                     "joint_minus_pattern_px": round(d, 2), "joint_minus_pattern_in": round(d / px_per_in, 4)}
    # pitch check: try nearby pitches and keep the sharpest comb for each line set
    for name, arr, ax in (("pattern", pat, 0), ("joint", grout, 0)):
        best = max(((peaks(arr.mean(ax), p)[1], p) for p in np.linspace(pitch * 0.94, pitch * 1.06, 241)))
        out[name + "_best_pitch_x_px"] = round(best[1], 2)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
