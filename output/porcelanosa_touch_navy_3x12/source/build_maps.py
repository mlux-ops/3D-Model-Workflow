"""Touch Navy 3x12 (L'Antic Colonial / Porcelanosa, SKU 100333142): colour, bump and
normal maps for two Revit materials.

  Flat      - only the flat pieces of the box.
  Textured  - only the textured pieces, a random per-piece mix of the four textures
              seen on the manufacturer swatch: vertical combed lines, small-square grid,
              dot dimples and diagonal brushed strokes.

Facts (tech sheet references/tech_100333142.pdf): face 3 19/128 x 11 13/16 in = 80 x 300 mm,
8.5 mm thick, gloss ceramic, not rectified, shade V4, grout Colorstuk Antracita (dark).
"Each box contains flat pieces and pieces with the various textures in a random percentage."
Joint width is NOT stated: 2.0 mm is assumed (module 302 x 82 mm).

Layout: VERTICAL STACK BOND (user instructions 2026-11-13: stacked, not common bond; then
'use vertical stack'). The atlas is built with pieces horizontal and the finished height and
colour are rotated 90 deg, so the delivered maps have pieces standing 80 wide x 300 tall, joints continuous both ways, 6 pieces x 12 courses = 1812 x 984 mm.
4 px/mm. Every map is periodic, so it tiles seamlessly; the 12-course count is even so
any whole number of modules wraps.

Texture pitches and angles come from source/piece_measurements.json (FFT of the unique
swatch pieces after mapping each onto the real 80 x 300 mm face). The swatch is a 1.8 px/mm
render, so the relief is rebuilt procedurally rather than copied. Depth is not published:
the values below are estimates, kept as separate named terms (texture, pillow edge, joint).

Run from the product folder: C:/Python314/python.exe -P source/build_maps.py
"""
import json
import os
import struct
import sys
import zlib

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
RUN_DIR = os.path.dirname(HERE)

# ------------------------------------------------------------------ geometry (mm)
PX_PER_MM = 4
TILE_L, TILE_H = 300.0, 80.0          # tech sheet
JOINT = 2.0                            # ASSUMED, not published
MOD_L, MOD_H = TILE_L + JOINT, TILE_H + JOINT
N_ACROSS, N_ROWS = 6, 12               # 1812 x 984 mm (4 across repeated visibly in stack bond)
MOD_LP, MOD_HP = int(MOD_L * PX_PER_MM), int(MOD_H * PX_PER_MM)
W, H = N_ACROSS * MOD_LP, N_ROWS * MOD_HP
SAMPLE_MM = (N_ACROSS * MOD_L, N_ROWS * MOD_H)   # before the vertical rotation
VERTICAL = True          # user instruction 2026-11-13: vertical stack (pieces standing)

# ------------------------------------------------------------------ relief (mm)
GROUT_FLOOR = -1.20      # joint surface relative to the flat glaze face
PILLOW_DROP = 0.60       # rounded edge drop at the very edge
PILLOW_RUN = 2.50        # over this distance from the edge
CORNER_R = 1.50
EDGE_JITTER = 0.20       # non-rectified edge wander, +- mm
WAVE_RMS = 0.10          # glaze waviness, 40-140 mm wavelengths (20-70 mm read as hammered glints in Revit Realistic, run 1-2)
WAVE_LAMBDA = (40.0, 140.0)
BOW = 0.10               # per-piece bow / tilt amplitude
TEX_DEPTH = 0.45         # texture relief (dimensional rule: pronounced, separate term; 0.35 lost to glaze glints)
TEX_GAIN = {"vertical_lines": 1.0, "grid": 0.8, "dots": 1.0, "diagonal_strokes": 0.9}
TEXTURES = ["vertical_lines", "grid", "dots", "diagonal_strokes"]

# ------------------------------------------------------------------ colour
GROUT_SRGB = (58, 60, 63)  # Colorstuk Antracita, assumed value
PIECE_LUM_SD = 0.025       # per-piece tone spread (V4 shade; the swatch render is too uniform to measure it)
PIECE_LUM_CLIP = 1.5       # clip at +-1.5 sd so no single outlier piece becomes a repeat landmark
POOL_DARKEN = 0.10         # glaze pools in texture recesses: linear darkening at full depth
EDGE_LIGHTEN = 0.08        # glaze thins over the rounded edge
SEED = 20261113


def out_path(*parts):
    p = os.path.abspath(os.path.join(RUN_DIR, *parts))
    if not p.startswith(RUN_DIR + os.sep):
        raise RuntimeError("write outside run dir refused: " + p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def srgb_to_lin(c):
    c = np.asarray(c, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def write_png16(path, arr, rgb):
    a = np.clip(np.round(arr * 65535.0), 0, 65535).astype(">u2")
    h, w = a.shape[:2]
    raw = b"".join(b"\x00" + a[y].tobytes() for y in range(h))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 16, 2 if rgb else 0, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def png_header(path):
    with open(path, "rb") as f:
        b = f.read(26)
    w, h = struct.unpack(">II", b[16:24])
    return {"width": w, "height": h, "bit_depth": b[24], "color_type": b[25]}


def periodic_band_noise(rng, shape, lam_mm):
    """Seamless noise band-limited to wavelengths lam_mm, unit RMS."""
    mm_per_px = 1.0 / PX_PER_MM
    f = np.fft.fft2(rng.standard_normal(shape))
    fy = np.fft.fftfreq(shape[0], d=mm_per_px)[:, None]
    fx = np.fft.fftfreq(shape[1], d=mm_per_px)[None, :]
    fr = np.sqrt(fx ** 2 + fy ** 2)
    lo, hi = 1 / lam_mm[1], 1 / lam_mm[0]
    filt = np.exp(-0.5 * ((np.log(np.maximum(fr, 1e-9)) - np.log(np.sqrt(lo * hi))) / (0.5 * np.log(hi / lo))) ** 2)
    filt[0, 0] = 0
    n = np.real(np.fft.ifft2(f * filt))
    return n / n.std()


def smooth_field(rng, shape, sigma_mm):
    n = ndimage.gaussian_filter(rng.standard_normal(shape), sigma_mm * PX_PER_MM, mode="reflect")
    return n / (n.std() + 1e-12)


def smooth_1d(rng, n, sigma_mm):
    x = ndimage.gaussian_filter1d(rng.standard_normal(n), sigma_mm * PX_PER_MM, mode="reflect")
    return x / (x.std() + 1e-12)


# ------------------------------------------------------------------ line families
def line_family(s, rng, spacing, sigma, amp_range):
    """Grooves at random positions along coordinate s (mm). Returns depth 0..1."""
    lo, hi = s.min() - 3 * spacing[1], s.max() + 3 * spacing[1]
    pos = [lo + rng.uniform(0, spacing[1])]
    while pos[-1] < hi:
        pos.append(pos[-1] + rng.uniform(*spacing))
    pos = np.array(pos)
    amp = rng.uniform(*amp_range, size=pos.size)
    sig = rng.uniform(*sigma, size=pos.size)
    idx = np.clip(np.searchsorted(pos, s), 1, pos.size - 1)
    out = np.zeros_like(s)
    for k in (idx - 1, idx):
        d = s - pos[k]
        out = np.maximum(out, amp[k] * np.exp(-0.5 * (d / sig[k]) ** 2))
    return out


def tex_vertical_lines(u, v, rng):
    # measured: vertical grooves, irregular spacing 2.0-3.0 mm (FFT peaks at 1.97-3.03 mm, 0 deg)
    wob = 0.25 * smooth_1d(rng, v.shape[0], 12.0)[:, None] + 0.15 * smooth_field(rng, u.shape, 20.0)
    d = line_family(u + wob, rng, (1.8, 3.0), (0.20, 0.30), (0.55, 1.0))
    return d * (0.75 + 0.25 * np.tanh(smooth_field(rng, u.shape, 10.0)))


def tex_grid(u, v, rng):
    # measured: square-ish mesh, 2.24 mm pitch along the length, 2.59 mm across; wavy like cloth
    wu = 0.45 * smooth_field(rng, u.shape, 9.0)
    wv = 0.45 * smooth_field(rng, u.shape, 9.0)
    px, py = 2.24, 2.59
    fu = ((u + wu) / px) % 1.0
    fv = ((v + wv) / py) % 1.0
    du = np.minimum(fu, 1 - fu) * px          # distance to nearest thread, mm
    dv = np.minimum(fv, 1 - fv) * py
    thread = np.maximum(np.exp(-0.5 * (du / 0.30) ** 2), np.exp(-0.5 * (dv / 0.30) ** 2))
    return 1.0 - thread                       # cells recessed, raised threads


def tex_dots(u, v, rng):
    # measured: hexagonal dimples, ~3.0 mm pitch (FFT 2.96-3.12 mm); wavy rows as in the angled photo
    a = 3.0
    th = np.radians(rng.uniform(-8, 8))
    wu = 0.55 * smooth_field(rng, u.shape, 7.0)
    wv = 0.55 * smooth_field(rng, u.shape, 7.0)
    x = (u + wu) * np.cos(th) - (v + wv) * np.sin(th)
    y = (u + wu) * np.sin(th) + (v + wv) * np.cos(th)
    r3 = np.sqrt(3.0)
    q = (x - y / r3) / a
    r = (2 * y / r3) / a
    q0, r0 = np.floor(q), np.floor(r)
    best = np.full(u.shape, 1e9)
    for dq in (0, 1):
        for dr in (0, 1):
            cq, cr = q0 + dq, r0 + dr
            cx = a * (cq + cr / 2.0)
            cy = a * (cr * r3 / 2.0)
            best = np.minimum(best, np.hypot(x - cx, y - cy))
    R = 1.15
    return np.clip(1 - (best / R) ** 2, 0, None)


def tex_diagonal_strokes(u, v, rng):
    # measured: two crossing families of brushed scratches; wave-vectors ~25 deg and ~-59 deg,
    # i.e. strokes at about 115 deg (steep) and 31 deg (shallow) to the length; 2.1-3.3 mm periods
    out = np.zeros_like(u)
    mirror = rng.random() < 0.5
    uu = (TILE_L - u) if mirror else u
    # patches overlap so the whole face is brushed, as on the swatch piece
    patches = [(rng.uniform(100, 130), -30.0, rng.uniform(170, 210)),
               (rng.uniform(25, 38), rng.uniform(100, 140), 330.0),
               (rng.uniform(105, 125), rng.uniform(200, 250), 330.0)]
    for ang, start, end in patches:
        t = np.radians(ang)
        s = -uu * np.sin(t) + v * np.cos(t)
        along = uu * np.cos(t) + v * np.sin(t)
        s = s + 0.0006 * (along - along.mean()) ** 2 * rng.choice([-1, 1])   # slight brush arc
        d = line_family(s, rng, (0.7, 2.4), (0.12, 0.22), (0.3, 1.0))
        d *= 0.6 + 0.4 * np.tanh(1.5 * smooth_field(rng, u.shape, 6.0))      # strokes fade in and out
        mask = np.clip((uu - start) / 25.0, 0, 1) * np.clip((end - uu) / 25.0, 0, 1)
        out = np.maximum(out, d * mask)
    return np.clip(out, 0, 1)


TEX_FUN = {"vertical_lines": tex_vertical_lines, "grid": tex_grid, "dots": tex_dots,
           "diagonal_strokes": tex_diagonal_strokes}


# ------------------------------------------------------------------ layout
def neighbours(r, k):
    """Pieces touching (r,k) in a stack bond with wrap: left, right, above, below."""
    return {(r, (k - 1) % N_ACROSS), (r, (k + 1) % N_ACROSS),
            ((r - 1) % N_ROWS, k), ((r + 1) % N_ROWS, k)}


def layout_score(g):
    """Penalty for visible regularity: same texture two apart in a course or a column,
    and courses that repeat another course's sequence."""
    pen = 0
    for (r, k), t in g.items():
        pen += g[(r, (k + 2) % N_ACROSS)] == t
        pen += g[((r + 2) % N_ROWS, k)] == t
    rows = [tuple(g[(r, k)] for k in range(N_ACROSS)) for r in range(N_ROWS)]
    pen += 3 * (len(rows) - len(set(rows)))
    return pen


def textured_layout(rng):
    """Equal counts per texture, no equal 4-neighbours (wrap), and the least regular of
    many valid candidates (score above)."""
    n = N_ACROSS * N_ROWS
    best, best_score, tried = None, None, 0
    cells = [(r, k) for r in range(N_ROWS) for k in range(N_ACROSS)]
    for attempt in range(20000):
        bag = [TEXTURES[i % len(TEXTURES)] for i in range(n)]
        rng.shuffle(bag)
        g = {}
        ok = True
        for cell in cells:
            placed = False
            for j in range(len(bag)):
                if all(g.get(nb) != bag[j] for nb in neighbours(*cell)):
                    g[cell] = bag.pop(j)
                    placed = True
                    break
            if not placed:
                ok = False
                break
        if not ok or any(g[c] == g[nb] for c in g for nb in neighbours(*c)):
            continue
        tried += 1
        sc = layout_score(g)
        if best is None or sc < best_score:
            best, best_score = g, sc
        if best_score == 0 or tried >= 400:
            break
    if best is None:
        raise RuntimeError("no layout without equal neighbouring textures")
    # swap hill-climb: keep counts, keep the no-equal-neighbour rule, lower the penalty
    g = dict(best)
    for _ in range(60000):
        c1 = cells[int(rng.integers(len(cells)))]
        c2 = cells[int(rng.integers(len(cells)))]
        if g[c1] == g[c2]:
            continue
        g[c1], g[c2] = g[c2], g[c1]
        valid = all(g[c] != g[nb] for c in (c1, c2) for nb in neighbours(*c))
        sc = layout_score(g) if valid else None
        if valid and sc <= best_score:
            best_score = sc
        else:
            g[c1], g[c2] = g[c2], g[c1]
        if best_score == 0:
            break
    return g, {"valid_candidates": tried, "regularity_penalty": best_score}


# ------------------------------------------------------------------ build one material
def piece_clouding(rng, flat_pieces):
    """In-piece glaze clouding taken from the swatch's flat pieces (mean 1, +-8 % max)."""
    src = flat_pieces[int(rng.integers(len(flat_pieces)))]
    if rng.random() < 0.5:
        src = src[:, ::-1]
    if rng.random() < 0.5:
        src = src[::-1, ::-1]
    img = Image.fromarray(src.astype(np.float32), "F").resize((int(TILE_L * PX_PER_MM), int(TILE_H * PX_PER_MM)), Image.BICUBIC)
    a = np.asarray(img, dtype=np.float64)
    a = ndimage.gaussian_filter(a, 4.0 * PX_PER_MM, mode="reflect")
    a = a / a.mean()
    return 1 + np.clip(a - 1, -0.08, 0.08)


def build(kind, base_srgb, flat_pieces, rng):
    height = np.empty((H, W))
    texdep = np.zeros((H, W))
    edgew = np.zeros((H, W))
    face = np.zeros((H, W), bool)
    tone = np.ones((H, W, 3))
    layout = {}
    if kind == "textured":
        layout, layout_info = textured_layout(rng)
    jj = np.arange(MOD_LP)
    ii = np.arange(MOD_HP)
    u = (jj[None, :] + 0.5) / PX_PER_MM - JOINT / 2 + 0 * ii[:, None]
    v = (ii[:, None] + 0.5) / PX_PER_MM - JOINT / 2 + 0 * jj[None, :]
    piece_log = []
    for r in range(N_ROWS):
        for k in range(N_ACROSS):
            x0 = k * MOD_LP
            y0 = r * MOD_HP
            cols = (x0 + jj) % W
            rows = y0 + ii
            # rounded, slightly wandering outline (not rectified)
            ju = EDGE_JITTER * np.tanh(smooth_1d(rng, MOD_HP, 15.0))[:, None]
            ju2 = EDGE_JITTER * np.tanh(smooth_1d(rng, MOD_HP, 15.0))[:, None]
            jv = EDGE_JITTER * np.tanh(smooth_1d(rng, MOD_LP, 40.0))[None, :]
            jv2 = EDGE_JITTER * np.tanh(smooth_1d(rng, MOD_LP, 40.0))[None, :]
            dx = np.minimum(u - ju, TILE_L - u + ju2)
            dy = np.minimum(v - jv, TILE_H - v + jv2)
            corner = (dx < CORNER_R) & (dy < CORNER_R)
            d = np.where(corner, CORNER_R - np.hypot(CORNER_R - dx, CORNER_R - dy), np.minimum(dx, dy))
            inside = d >= 0
            t = np.clip(1 - d / PILLOW_RUN, 0, 1)                     # 1 at edge, 0 inward
            pillow = PILLOW_DROP * (1 - np.sqrt(np.clip(1 - t ** 2, 0, 1)))
            tilt = BOW * (rng.uniform(-1, 1) * (u / TILE_L - 0.5) * 2 + rng.uniform(-1, 1) * (v / TILE_H - 0.5) * 2
                          - abs(rng.uniform(0.3, 1)) * ((u / TILE_L - 0.5) * 2) ** 2) / 2
            tex = np.zeros_like(u)
            label = "flat"
            if kind == "textured":
                label = layout[(r, k)]
                tex = TEX_FUN[label](np.clip(u, 0, TILE_L), np.clip(v, 0, TILE_H), rng) * TEX_GAIN[label]
            fade = np.clip(d / PILLOW_RUN, 0, 1) ** 0.5                # moulded texture stops over the rounded edge
            h = np.where(inside, -pillow + tilt - TEX_DEPTH * tex * fade, GROUT_FLOOR)
            height[np.ix_(rows, cols)] = h
            texdep[np.ix_(rows, cols)] = np.where(inside, tex * fade, 0)
            edgew[np.ix_(rows, cols)] = np.where(inside, t, 0)
            face[np.ix_(rows, cols)] = inside
            g = float(np.clip(1 + PIECE_LUM_SD * rng.standard_normal(), 1 - PIECE_LUM_CLIP * PIECE_LUM_SD, 1 + PIECE_LUM_CLIP * PIECE_LUM_SD))
            hue = 1 + 0.01 * rng.standard_normal(3)
            cl = np.ones((MOD_HP, MOD_LP))
            cl_in = piece_clouding(rng, flat_pieces)
            iu = np.clip(((u + 0 * v) * PX_PER_MM).astype(int), 0, cl_in.shape[1] - 1)
            iv = np.clip(((v + 0 * u) * PX_PER_MM).astype(int), 0, cl_in.shape[0] - 1)
            cl = np.where(inside, cl_in[iv, iu], 1.0)
            tone[np.ix_(rows, cols)] = (g * cl)[..., None] * hue[None, None, :]
            piece_log.append({"row": r, "col": k, "texture": label, "tone_gain": round(g, 4)})

    wav = WAVE_RMS * periodic_band_noise(rng, (H, W), WAVE_LAMBDA)
    height = np.where(face, height + wav, GROUT_FLOOR + 0.02 * periodic_band_noise(rng, (H, W), (0.5, 3.0)))

    base_lin = srgb_to_lin(np.array(base_srgb) / 255.0)
    grout_lin = srgb_to_lin(np.array(GROUT_SRGB) / 255.0)
    col = base_lin[None, None, :] * tone
    col *= (1 - POOL_DARKEN * texdep)[..., None]
    col *= (1 + EDGE_LIGHTEN * edgew)[..., None]
    grit = 1 + 0.04 * periodic_band_noise(rng, (H, W), (0.5, 4.0))
    col = np.where(face[..., None], col, grout_lin[None, None, :] * grit[..., None])
    # soft 0.5 mm transition at the face/joint boundary so the colour edge is not a pixel step
    m = ndimage.gaussian_filter(face.astype(float), 0.5 * PX_PER_MM, mode="wrap")
    blend = np.clip(m, 0, 1)[..., None]
    col = blend * np.where(face[..., None], col, base_lin[None, None, :]) + (1 - blend) * grout_lin[None, None, :] * grit[..., None]

    face_h = height[face]
    stats = {
        "height_min_mm": float(height.min()), "height_max_mm": float(height.max()),
        "face_min_mm": float(face_h.min()), "face_p01_mm": float(np.percentile(face_h, 1)),
        "grout_floor_mm": GROUT_FLOOR, "clearance_mm": float(face_h.min() - GROUT_FLOOR),
        "texture_relief_mm": float(TEX_DEPTH * texdep.max()),
        "grout_step_mm": float(-GROUT_FLOOR),
        "face_fraction": float(face.mean()),
    }
    return height, col, face, texdep, piece_log, stats, layout


def normal_from_height(h):
    """OpenGL tangent normal (green = +Y up). Periodic central differences, true mm scale."""
    mm = 1.0 / PX_PER_MM
    dhdx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * mm)
    dhdrow = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * mm)
    nx, ny, nz = -dhdx, dhdrow, np.ones_like(h)       # dh/dy_up = -dh/drow
    n = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    return np.stack([nx / n, ny / n, nz / n], -1)


def shade(nrm, az_deg, alt_deg):
    az, alt = np.radians(az_deg), np.radians(alt_deg)
    L = np.array([np.cos(alt) * np.cos(az), np.cos(alt) * np.sin(az), np.sin(alt)])
    return np.clip((nrm * L).sum(-1), 0, 1)


def save_jpg(arr01, path, size=None):
    im = Image.fromarray(np.clip(arr01 * 255, 0, 255).astype(np.uint8))
    if size:
        im = im.resize(size, Image.LANCZOS)
    im.save(path, quality=90)


def wrap_error(a):
    """Mean |edge step| across the wrap divided by the mean interior step (1.0 = seamless)."""
    a = np.asarray(a, dtype=np.float64)
    inner_x = np.abs(np.diff(a, axis=1)).mean()
    inner_y = np.abs(np.diff(a, axis=0)).mean()
    return (float(np.abs(a[:, 0] - a[:, -1]).mean() / inner_x), float(np.abs(a[0] - a[-1]).mean() / inner_y))


def main():
    meas = json.load(open(os.path.join(HERE, "piece_measurements.json")))
    flats = [k for k, v in meas["pieces"].items() if v["label"] == "flat"]
    base = np.median([meas["pieces"][k]["median_rgb"] for k in meas["pieces"]], axis=0)
    flat_pieces = [np.asarray(Image.open(os.path.join(HERE, "pieces", k + ".png")).convert("L"), dtype=np.float64) for k in flats]
    report = {"sample_size_mm": SAMPLE_MM, "pixels": [W, H], "px_per_mm": PX_PER_MM,
              "tile_mm": [TILE_L, TILE_H], "joint_mm_assumed": JOINT, "layout": ("stack bond, pieces VERTICAL (80 wide x 300 tall)" if VERTICAL else "stack bond, pieces horizontal"), "sample_size_mm_final": ([N_ROWS * MOD_H, N_ACROSS * MOD_L] if VERTICAL else [N_ACROSS * MOD_L, N_ROWS * MOD_H]),
              "base_srgb_from_swatch": [round(float(c), 1) for c in base], "grout_srgb_assumed": GROUT_SRGB,
              "flat_pieces_for_clouding": flats, "seed": SEED, "materials": {}}
    for kind in ("flat", "textured"):
        rng = np.random.default_rng(SEED + (0 if kind == "flat" else 1))
        h, col, face, texdep, plog, stats, layout = build(kind, base, flat_pieces, rng)
        del face, texdep
        name = "TouchNavy_" + kind.capitalize()
        if VERTICAL:
            # Stand every piece up: rotate the finished height and colour 90 deg CCW, then derive
            # the normal map from the rotated height, so normals are correct for the new frame.
            # Each piece's moulded texture turns with the piece, as it does when laid vertically.
            h = np.ascontiguousarray(np.rot90(h))
            col = np.ascontiguousarray(np.rot90(col))
        Ho, Wo = h.shape
        lo, hi = h.min(), h.max()
        bump = (h - lo) / (hi - lo)
        nrm = normal_from_height(h)
        srgb = lin_to_srgb(col)
        p_col = out_path("textures", name + "_Color.png")
        p_bump = out_path("textures", name + "_Bump16.png")
        p_nrm = out_path("textures", name + "_Normal16_OpenGL.png")
        Image.fromarray(np.clip(np.round(srgb * 255), 0, 255).astype(np.uint8)).save(p_col, optimize=True)
        write_png16(p_bump, bump, rgb=False)
        write_png16(p_nrm, (nrm + 1) / 2, rgb=True)
        # ---------------- previews
        sz = (Wo // 4, Ho // 4)
        save_jpg(srgb, out_path("source", "_PREVIEW_" + name + "_Color.jpg"), sz)
        g = shade(nrm, 180, 15)
        save_jpg(g, out_path("source", "_PREVIEW_" + name + "_grazing15_from_left.jpg"), sz)
        # 2x2 wrap at reduced size
        small = np.asarray(Image.fromarray(np.clip(np.round(srgb * 255), 0, 255).astype(np.uint8)).resize((Wo // 8, Ho // 8), Image.LANCZOS))
        Image.fromarray(np.tile(small, (2, 2, 1))).save(out_path("source", "_PREVIEW_" + name + "_wrap2x2.jpg"), quality=90)
        # full-res close-up at the four-way wrap corner, colour lit by grazing light
        cy, cx = 0, 0
        cr = np.roll(np.roll(srgb, 600, 0), 1200, 1)[:1200, :2400]
        nr = np.roll(np.roll(nrm, 600, 0), 1200, 1)[:1200, :2400]
        lit = cr * (0.35 + 0.9 * shade(nr, 180, 20))[..., None]
        save_jpg(lit, out_path("source", "_PREVIEW_" + name + "_wrapcorner_grazing_300x600mm.jpg"), (1200, 600))
        # room-scale: 3x3 repeats, about 3.6 x 3.0 m
        room = np.tile(np.asarray(Image.fromarray(np.clip(np.round(srgb * 255), 0, 255).astype(np.uint8)).resize((Wo // 12, Ho // 12), Image.LANCZOS)), (3, 3, 1))
        Image.fromarray(room).save(out_path("source", "_PREVIEW_" + name + "_room_3x3.jpg"), quality=90)
        rep = {"files": {}, "relief": stats, "bump_range_mm": [float(lo), float(hi)],
               "bump_mm_per_full_range": float(hi - lo), "pieces": plog,
               "wrap_ratio": {"color": wrap_error(srgb.mean(-1)), "bump": wrap_error(bump),
                              "normal_r": wrap_error(nrm[..., 0]), "normal_g": wrap_error(nrm[..., 1])}}
        if kind == "textured":
            counts = {t: sum(1 for v in layout.values() if v == t) for t in TEXTURES}
            eq = sum(1 for c in layout for nb in neighbours(*c) if layout[c] == layout[nb])
            rep["texture_counts"] = counts
            rep["equal_texture_neighbour_pairs"] = eq
            rep["layout_regularity_penalty"] = layout_score(layout)
            rep["layout_grid"] = [" ".join({"vertical_lines": "L", "grid": "G", "dots": "O", "diagonal_strokes": "S"}[layout[(r, k)]] for k in range(N_ACROSS)) for r in range(N_ROWS)]
            # per-texture close-ups under grazing light: one full piece each
            for t in TEXTURES:
                r, k = next(c for c, v in layout.items() if v == t)
                x0 = k * MOD_LP
                y0 = r * MOD_HP
                if VERTICAL:   # old (y, x) -> new (W-1-x, y)
                    patch_n = nrm[W - x0 - MOD_LP:W - x0, y0:y0 + MOD_HP]
                    patch_c = srgb[W - x0 - MOD_LP:W - x0, y0:y0 + MOD_HP]
                else:
                    patch_n = nrm[y0:y0 + MOD_HP, x0:x0 + MOD_LP]
                    patch_c = srgb[y0:y0 + MOD_HP, x0:x0 + MOD_LP]
                lit = patch_c * (0.35 + 0.9 * shade(patch_n, 160, 15))[..., None]
                save_jpg(lit, out_path("source", "_PREVIEW_piece_" + t + "_grazing.jpg"))
        for p in (p_col, p_bump, p_nrm):
            rep["files"][os.path.basename(p)] = dict(png_header(p), bytes=os.path.getsize(p))
        report["materials"][name] = rep
        del h, col, nrm, bump, srgb
    with open(out_path("source", "build_report.json"), "w", newline="\n") as f:
        json.dump(report, f, indent=1)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "pieces"} for k, v in report["materials"].items()}, indent=1))


if __name__ == "__main__":
    sys.exit(main())
