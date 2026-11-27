"""Build editorial R04 source-evidence review plates for two North bathrooms.

These boards juxtapose unchanged saved r01 native renders and preserved real
supplier product photographs. They do NOT synthesize a revised-model render,
create a tile texture atlas, or edit any source input. All writes are isolated
to the directory containing this script.
"""

from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageStat


OUTPUT = Path(__file__).resolve().parent
TASK_ROOT = OUTPUT.parents[1]
REPO = TASK_ROOT.parents[1]
EVIDENCE = TASK_ROOT / "agents" / "north_secondary" / "evidence"
CLAY_EVIDENCE = TASK_ROOT / "agents" / "south_bath4" / "evidence"
NATIVE = REPO / "output" / "wieland_bathroom_continuation_20261122" / "native" / "delivery" / "review"

W, H = 2048, 1510
BG = (248, 248, 244)
INK = (36, 45, 42)
MUTED = (99, 106, 100)
LINE = (207, 211, 204)
WOOD = (142, 95, 65)
ACCENT = (76, 109, 92)
ALERT = (153, 84, 55)
WHITE = (255, 255, 253)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for segment in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(segment)
    return digest.hexdigest()


def font(size: int, serif: bool = False, strong: bool = False) -> ImageFont.FreeTypeFont:
    if serif:
        candidates = [r"C:\Windows\Fonts\georgiab.ttf" if strong else r"C:\Windows\Fonts\georgia.ttf"]
    elif strong:
        candidates = [r"C:\Windows\Fonts\segoeuib.ttf", r"C:\Windows\Fonts\arialbd.ttf"]
    else:
        candidates = [r"C:\Windows\Fonts\segoeui.ttf", r"C:\Windows\Fonts\arial.ttf"]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default(size=size)


F_HEAD = font(44, serif=True)
F_H2 = font(29, serif=True)
F_LABEL = font(20, strong=True)
F_BODY = font(20)
F_SMALL = font(17)
F_TINY = font(15)


def draw_text(draw: ImageDraw.ImageDraw, text: str, x: int, y: int, *,
              width: int, font_obj: ImageFont.FreeTypeFont = F_BODY,
              fill: tuple[int, int, int] = INK, line_height: int = 28,
              max_lines: int | None = None) -> int:
    """Return the next Y. Avoid run-on lines that collide with neighboring cards."""
    words = text.replace("\n", " \n ").split(" ")
    lines: list[str] = []
    current = ""
    for token in words:
        if token == "\n":
            if current:
                lines.append(current)
            current = ""
            continue
        if not token:
            continue
        test = (current + " " + token).strip()
        if current and draw.textlength(test, font=font_obj) > width:
            lines.append(current)
            current = token
        else:
            current = test
    if current:
        lines.append(current)
    if max_lines is not None and len(lines) > max_lines:
        raise ValueError(f"Text overflow: {len(lines)} lines exceeds {max_lines}: {text[:95]}")
    for line in lines:
        draw.text((x, y), line, fill=fill, font=font_obj)
        y += line_height
    return y


def paste_fit(canvas: Image.Image, path: Path, area: tuple[int, int, int, int],
              *, fit: str = "cover", crop_capri: bool = False) -> dict:
    if not path.is_file():
        raise FileNotFoundError(f"Missing preserved image: {path}")
    with Image.open(path) as source:
        image = source.convert("RGB")
        original_size = image.size
        if crop_capri:
            w, h = image.size
            # Image contains one actual photographed face inside a large white canvas.
            # Cropping white background is an editorial chip, not a face-library asset.
            image = image.crop((int(w * 0.11), int(h * 0.35), int(w * 0.89), int(h * 0.66)))
        x, y, box_w, box_h = area
        if fit == "contain":
            resized = ImageOps.contain(image, (box_w, box_h), Image.Resampling.LANCZOS)
            px = x + (box_w - resized.width) // 2
            py = y + (box_h - resized.height) // 2
        else:
            resized = ImageOps.fit(image, (box_w, box_h), Image.Resampling.LANCZOS, centering=(0.5, 0.5))
            px, py = x, y
        canvas.paste(resized, (px, py))
    return {"path": str(path), "sha256": sha256(path), "original_dimensions": list(original_size),
            "editorial_crop": bool(crop_capri), "fit": fit}


def mean_chip_rgb(path: Path, *, crop_capri: bool = False) -> tuple[int, int, int]:
    with Image.open(path) as image:
        sample = image.convert("RGB")
        if crop_capri:
            w, h = sample.size
            sample = sample.crop((int(w * .11), int(h * .35), int(w * .89), int(h * .66)))
        # Median avoids extreme highlights / baked grout in source photograph;
        # this drives only the labelled not-to-scale routing diagram.
        med = ImageStat.Stat(sample).median
        return tuple(int(v) for v in med[:3])


def rounded_rect(draw, rect, fill):
    draw.rounded_rectangle(rect, radius=10, fill=fill)


def routing(draw: ImageDraw.ImageDraw, x: int, y: int, labels: list[str], colors: list[tuple[int, int, int]]):
    count = len(labels)
    gap = 8
    chip_w = int((498 - (count - 1) * gap) / count)
    for i, (label, color) in enumerate(zip(labels, colors)):
        bx = x + i * (chip_w + gap)
        bg = tuple(max(0, min(255, z)) for z in color)
        rounded_rect(draw, (bx, y, bx + chip_w, y + 99), bg)
        bright = sum(0.2126 * bg[0] + 0.7152 * bg[1] + 0.0722 * bg[2] for _ in [0])
        fg = INK if bright > 145 else WHITE
        for k, wordline in enumerate(label.split("\n")):
            if draw.textlength(wordline, font=F_SMALL) > chip_w - 12:
                raise ValueError(f"Routing label too long: {wordline}")
            draw.text((bx + 12, y + 20 + 25 * k), wordline, fill=fg, font=F_SMALL)


def stage_base(room: int, wet: Path, vanity: Path) -> tuple[Image.Image, ImageDraw.ImageDraw, list[dict]]:
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, W, 12), fill=ACCENT)
    draw_text(draw, "1529 N WIELAND   /   NORTH SECONDARY", 78, 48, width=830,
              font_obj=F_LABEL, fill=ACCENT, line_height=28)
    draw_text(draw, f"Bath {room} | revised material directions", 78, 83,
              width=1420, font_obj=F_HEAD, line_height=56)
    draw.text((1496, 61), "R04  /  22 NOV 2026", font=F_LABEL, fill=MUTED)
    draw.text((1496, 96), "SOURCE EVIDENCE / NO AFTER RENDER", font=F_SMALL, fill=ALERT)
    draw.line((78, 180, 1965, 180), fill=LINE, width=2)

    draw.text((78, 214), "EXISTING R01 — UNCHANGED NATIVE VIEWS", fill=MUTED, font=F_LABEL)
    records = []
    records.append(paste_fit(image, wet, (78, 259, 736, 510), fit="contain"))
    draw.text((78, 781), f"BATH {room} / SHOWER   •   saved r01 image", fill=MUTED, font=F_SMALL)
    records.append(paste_fit(image, vanity, (78, 827, 736, 510), fit="contain"))
    draw.text((78, 1348), f"BATH {room} / VANITY   •   saved r01 image", fill=MUTED, font=F_SMALL)
    draw.line((837, 209, 837, 1390), fill=LINE, width=2)
    return image, draw, records


def option_chip(draw, canvas, x, title, subtitle, assets: list[tuple[Path, str, bool]], records):
    draw.text((x, 218), title, fill=ACCENT, font=F_H2)
    draw_text(draw, subtitle, x, 261, width=492, font_obj=F_SMALL, fill=MUTED,
              line_height=22, max_lines=2)
    if len(assets) == 1:
        p, label, cp = assets[0]
        records.append(paste_fit(canvas, p, (x, 312, 500, 261), crop_capri=cp))
        draw_text(draw, label, x, 587, width=497, font_obj=F_SMALL,
                  line_height=22, max_lines=3)
    else:
        for i, (p, label, cp) in enumerate(assets):
            px = x + i * 254
            records.append(paste_fit(canvas, p, (px, 312, 246, 261), crop_capri=cp))
            draw_text(draw, label, px, 587, width=237, font_obj=F_SMALL,
                      line_height=22, max_lines=3)
    draw.line((x, 686, x + 500, 686), fill=LINE, width=2)


def detail(draw, x, labels, colors, scope, revision, gates):
    draw.text((x, 710), "EXISTING WALL ROUTING / SCHEMATIC", font=F_LABEL, fill=INK)
    routing(draw, x, 752, labels, colors)
    draw_text(draw, scope, x, 863, width=498, font_obj=F_SMALL, fill=MUTED,
              line_height=23, max_lines=2)
    draw.text((x, 938), "ARCHITECTURAL REVISION", font=F_LABEL, fill=INK)
    draw_text(draw, revision, x, 978, width=498, font_obj=F_BODY,
              line_height=29, max_lines=5)
    draw.text((x, 1165), "STILL REQUIRED FOR REVIEW", font=F_LABEL, fill=ALERT)
    draw_text(draw, gates, x, 1206, width=496, font_obj=F_SMALL,
              line_height=25, max_lines=5)


def build_bath2() -> dict:
    wet = NATIVE / "renders/North/North-Bath-2-shower.jpg"
    vanity = NATIVE / "renders-r02/North/North-Bath-2-vanity.jpg"
    cordova = EVIDENCE / "msi_cordova_avorio_review.jpg"
    chalk = EVIDENCE / "elm_cozy_chalk_review.jpg"
    clay = CLAY_EVIDENCE / "clay_swatch.jpg"
    im, draw, receipts = stage_base(2, wet, vanity)
    ax, bx = 872, 1420

    option_chip(draw, im, ax, "A   /   FRAMED RECESS", "Leading study  •  two related mineral fields",
                [(cordova, "CORDOVA  /  back + real niche\nLaid multi-tile photo; grout visible", False),
                 (chalk, "COZY CHALK  /  low return\n+ controls and full vanity wall", False)], receipts)
    option_chip(draw, im, bx, "B   /   CLAY ENVELOPE", "Warm single-family wall / floor expression",
                [(clay, "CORTAR CLAY SOFT  /  all wall planes\nSquare color swatch, NOT 24x48 face", False)], receipts)

    cordova_color = mean_chip_rgb(cordova)
    chalk_color = mean_chip_rgb(chalk)
    clay_color = mean_chip_rgb(clay)
    detail(draw, ax,
           ["LOW RETURN\nCHALK", "BACK + NICHE\nCORDOVA", "CONTROL +\nVANITY CHALK"],
           [chalk_color, cordova_color, chalk_color],
           "Retained Cortar Clay 12x24 floor, original white tub, white basin and chrome.",
           "Only the actual recessed back receives directional Cordova. The low wet return and cap change from Cordova to Chalk; the entire shared controls/vanity plane remains Chalk.",
           "Niche opening 457.2mm and recess 88.9mm; horizontal sill fall not modeled. Ecostat trim rises 74.8mm above 48in wall cap. Real Cordova faces, lot bodies and trim support held.")
    detail(draw, bx,
           ["LOW RETURN\nCLAY", "BACK + NICHE\nCLAY", "CONTROL +\nVANITY CLAY"],
           [clay_color] * 3,
           "Retained Cortar Clay Soft 12x24 floor and all existing fixtures/white basins.",
           "Replace R03A Dove with real flat Cortar Clay Soft 24x48 on every current wet/dry wall. One warm body family ties the physical recess to the retained smaller floor module.",
           "Clay official 598x1198mm wall body, 2mm study joints. Exact wall lot, genuine 24x48 faces, niche cuts, corner edges and neutral full-room light comparison remain held.")

    draw.line((78, 1412, 1970, 1412), fill=LINE, width=2)
    draw_text(draw, "MODEL DATA, NOT FIELD SURVEY   /   Existing tub geometry and bathroom fixtures are not modified."
              "  No approval, procurement, or native R04 candidate is represented.",
              80, 1430, width=1880, font_obj=F_SMALL, fill=MUTED, line_height=22)
    out = OUTPUT / "NORTH_BATH_2_R04_REVIEW_PLATE.png"
    im.save(out, format="PNG", optimize=True)
    return {"room": "North Bath 2", "output": str(out), "output_sha256": sha256(out),
            "size": list(im.size), "inputs": receipts, "is_native_candidate_render": False}


def build_bath3() -> dict:
    wet = NATIVE / "renders/North/North-Bath-3-shower.jpg"
    vanity = NATIVE / "renders-r02/North/North-Bath-3-vanity.jpg"
    sage = EVIDENCE / "elm_cozy_sage_review.jpg"
    capri = EVIDENCE / "capri_oyster_detail_review.jpg"
    im, draw, receipts = stage_base(3, wet, vanity)
    ax, bx = 872, 1420
    option_chip(draw, im, ax, "A   /   SAGE SHOWER", "Leading identity  •  true green / wood / white",
                [(sage, "COZY SAGE  /  existing wet liners only\nOne genuine supplier face reference", False)], receipts)
    option_chip(draw, im, bx, "B   /   OYSTER SHOWER", "Pale alternative  •  existing wood and dark metal",
                [(capri, "CAPRI OYSTER 101487718 / wet only\nOne real face cropped from white canvas", True)], receipts)
    sage_color = mean_chip_rgb(sage)
    capri_color = mean_chip_rgb(capri, crop_capri=True)
    detail(draw, ax,
           ["WEST LINER\nSAGE", "BACK LINER\nSAGE", "EAST LINER\nSAGE"],
           [sage_color] * 3,
           "Dry vanity/rail wall stays White Dove paint. Retained Grey level floor + existing point-drain pan.",
           "R03A tiled the dry vanity backing. R04 keeps it in source White Dove paint, making Sage a deliberate, bounded shower portal around the unchanged walnut-looking cabinet and white basin.",
           "Six original wet liner polygons; Sage 05222/05222A code and actual body unverified. Source dry wall is only 13.507mm behind faucet box; native full-room/edge/face QA pending.")
    detail(draw, bx,
           ["WEST LINER\nCAPRI", "BACK LINER\nCAPRI", "EAST LINER\nCAPRI"],
           [capri_color] * 3,
           "Same White Dove dry face, original wood/white basin, Grey floor, BNX point-drain pan.",
           "Capri is limited to the same three existing wet liners as Sage. Conditional five-course geometry from the actual 598.932x1200.912mm listed body; no fictitious pale dry tile overlay.",
           "3.175mm study joints/perimeters (perimeters unapproved). Full faces/caliber, bores, wet mount/gasket, dry stops, physical pan cuts and neutral whole-room proof pending.")

    draw.line((78, 1412, 1970, 1412), fill=LINE, width=2)
    draw_text(draw, "EXISTING WEST/BACK/EAST LINERS 850.901 / 1498.600 / 850.901 mm x 2764.599 mm."
              "  Black Onyx and Brushed Black Chrome stay distinct; no new niche, pan or fixture.",
              80, 1430, width=1880, font_obj=F_SMALL, fill=MUTED, line_height=22)
    out = OUTPUT / "NORTH_BATH_3_R04_REVIEW_PLATE.png"
    im.save(out, format="PNG", optimize=True)
    return {"room": "North Bath 3", "output": str(out), "output_sha256": sha256(out),
            "size": list(im.size), "inputs": receipts, "is_native_candidate_render": False}


def main():
    manifest = json.loads((NATIVE / "review-manifest.json").read_text(encoding="utf-8"))
    lookup = {row["relativePath"]: row["sha256"] for row in manifest["finalViews"]}
    required = [
        "renders/North/North-Bath-2-shower.jpg",
        "renders-r02/North/North-Bath-2-vanity.jpg",
        "renders/North/North-Bath-3-shower.jpg",
        "renders-r02/North/North-Bath-3-vanity.jpg",
    ]
    for rel in required:
        assert rel in lookup, f"Native review manifest missing {rel}"
        actual = sha256(NATIVE / rel)
        assert actual == lookup[rel], f"Immutable native photo hash changed: {rel}"

    outputs = [build_bath2(), build_bath3()]
    receipt = {
        "revision": "R04",
        "created": str(date.today()),
        "author": "worker-15 North Secondary",
        "status": "EDITORIAL SOURCE EVIDENCE ONLY — NO CANDIDATE NATIVE IMAGES OR APPROVAL",
        "native_source_blend_sha256": "76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d",
        "baseline_image_manifest_validated": True,
        "native_image_paths_and_sha256": {relative: lookup[relative] for relative in required},
        "outputs": outputs,
        "image_processing": "proportional baseline photo resize/contain; product swatch fit/crop and labelled planar routing illustration only; never projected onto baseline or mislabelled native render",
        "open_gates": ["independent R04 technical QA", "independent luxury critic", "lot and authentic face libraries", "fixture/substrate/wet edge/point drain sections", "saved matched derivative Blender proof", "prime/owner decision"],
    }
    receipt_file = OUTPUT / "R04_ASSET_RECEIPT.json"
    receipt_file.write_text(json.dumps(receipt, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"plates": [p["output"] for p in outputs],
                      "plate_sha256": [p["output_sha256"] for p in outputs],
                      "baseline_verified": len(required),
                      "receipt": str(receipt_file)}, indent=2))


if __name__ == "__main__":
    main()
