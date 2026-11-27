"""Create one source-faithful R08 North Bath4 decision board.

Inputs: unmodified full r01 North Bath4 source renders and existing genuine
ELM Cortar square color references. The option diagrams are schematic:
no original photo is recolored, no native candidate render is implied.
Writes R08_N4_* files only, within the assigned worker directory.
"""
from __future__ import annotations

from pathlib import Path
import hashlib
import json
from PIL import Image, ImageDraw, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[2]
ROOM_IMAGES = PROJECT / "wieland_bathroom_continuation_20261122/native/delivery/review/renders/North"
MATERIAL_IMAGES = PROJECT / "wieland1529_tile_refinement_20261122/agents/north_compact/references"
INPUTS = {
    "wet_source": ROOM_IMAGES / "North-Bath-4-shower.jpg",
    "dry_source": ROOM_IMAGES / "North-Bath-4-overview.jpg",
    "clay_square_reference": MATERIAL_IMAGES / "cortar_clay_800.jpg",
    "bone_square_reference": MATERIAL_IMAGES / "cortar_bone_800.jpg",
}
EXPECTED_R01 = {
    "wet_source": "c25c2f47afca022b00e3dd2e5352376c76a4a83680bc42a821ef3026dd2c40fe",
    "dry_source": "25381030f022c3df5a75e5643f7275047fb9e73cdfd370f52a23a1855bcbd131",
}
OUT = ROOT / "R08_N4_ORIGINAL_SOURCE_DECISION_BOARD.png"
RECEIPT = ROOT / "R08_N4_SOURCE_BOARD_RECEIPT.json"

W, H = 2850, 1950
BG = "#f6f5f1"
INK = "#292c2c"
MUTED = "#626b69"
LINE = "#c8cac6"
WHITE = "#ffffff"
GRAPHITE = "#585855"
CLAY = "#a69a87"
BONE = "#e6e1d6"
ACCENT = "#526064"


def filehash(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as reader:
        for chunk in iter(lambda: reader.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def typeface(size: int, heavy=False):
    paths = [
        "C:/Windows/Fonts/arialbd.ttf" if heavy else "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if heavy else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for name in paths:
        if Path(name).is_file():
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()


def label(draw, x, y, message, size=23, bold=False, color=INK, width=None, leading=1.34):
    face = typeface(size, bold)
    for section in message.split("\n"):
        words = section.split()
        line = ""
        for word in words:
            candidate = (line + " " + word).strip()
            if width and line and draw.textbbox((0, 0), candidate, font=face)[2] > width:
                draw.text((round(x), round(y)), line, font=face, fill=color)
                y += int(size * leading)
                line = word
            else:
                line = candidate
        if line:
            draw.text((round(x), round(y)), line, font=face, fill=color)
            y += int(size * leading)
    return y


def panel(draw, x, y, w, h, heading, index=None):
    draw.rounded_rectangle((x, y, x + w, y + h), radius=14, fill=WHITE, outline=LINE, width=2)
    title = f"{index}  {heading}" if index else heading
    label(draw, x + 24, y + 20, title, 27, True)
    draw.line((x + 24, y + 75, x + w - 24, y + 75), fill=LINE, width=2)


def place(image, path, x, y, w, h):
    original = Image.open(path).convert("RGB")
    scaled = ImageOps.contain(original, (w, h), Image.Resampling.LANCZOS)
    dx = x + (w - scaled.width) // 2
    dy = y + (h - scaled.height) // 2
    image.paste(scaled, (dx, dy))
    ImageDraw.Draw(image).rectangle((dx, dy, dx + scaled.width, dy + scaled.height), outline=LINE, width=2)


def architecture(draw, x, y, a, b, c):
    """Three original perpendicular wet faces; color fills are diagrams only."""
    # Source-derived wall topology (not scale): A has white fixture contacts,
    # B includes the real 25.4-mm stepped shared host, C has white escutcheons.
    lx, by, span = x + 162, y + 22, 465
    draw.rectangle((lx + 12, by, lx + span - 12, by + 33), fill=b, outline=INK, width=3)
    draw.rectangle((lx, by + 35, lx + 37, by + 306), fill=a, outline=INK, width=3)
    draw.rectangle((lx + span - 37, by + 35, lx + span, by + 306), fill=c, outline=INK, width=3)
    draw.line((lx + 16, by + 55, lx + 16, by + 297), fill="#777670", width=2)
    draw.line((lx + 7, by + 32, lx + 7, by + 46), fill=INK, width=3)
    # Real existing step is vertical back liner at upper Z (diagram callout only).
    draw.line((lx + 114, by + 11, lx + 158, by + 11), fill=INK, width=3)
    draw.line((lx + 114, by + 11, lx + 114, by + 31), fill=INK, width=2)
    label(draw, lx + 110, by - 18, "B / stepped back liner", 20, True)
    label(draw, lx - 8, by + 315, "A / white fitting wall", 20, True)
    label(draw, lx + span - 140, by + 348, "C / opposite wet face", 19, False, MUTED)
    label(draw, lx + 63, by + 245, "OPEN TO ORIGINAL DRY ROOM", 19, False, MUTED)


def option(draw, image, left, title, subline, colors, score, body, bottom, refs=False):
    top = 950
    panel(draw, left, top, 890, 882, title)
    label(draw, left + 28, top + 92, subline, 23, True, MUTED, width=830)
    architecture(draw, left + 32, top + 147, *colors)
    label(draw, left + 28, top + 585, score, 25, True, INK)
    label(draw, left + 28, top + 638, body, 22, False, MUTED, width=830)
    label(draw, left + 28, top + 755, bottom, 22, True, ACCENT, width=830)


def main():
    for name, path in INPUTS.items():
        if not path.is_file():
            raise FileNotFoundError(f"Source missing: {name}: {path}")
        if name in EXPECTED_R01 and filehash(path) != EXPECTED_R01[name]:
            raise ValueError(f"Original source SHA256 mismatch: {name}")

    image = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, W, 17), fill=INK)
    label(d, 61, 35, "1529 N WIELAND / NORTH BATH4 / FINITE R08 DECISION", 25, True, MUTED)
    label(d, 61, 78, "Hold the composition. Resolve the room.", 53, True)
    label(d, 61, 155, "Original graphite vs R04 all-Clay vs R07 Clay/Bone | previously scored proposals, no new R08 material", 24, False, MUTED)
    d.line((59, 214, W - 60, 214), fill=LINE, width=3)

    panel(d, 59, 240, 891, 680, "ORIGINAL WET SHOWER", "01")
    panel(d, 974, 240, 890, 680, "ORIGINAL DRY / BATHING ZONE", "02")
    panel(d, 1888, 240, 901, 680, "CONSTRUCTION + SOURCE CONTROL", "03")
    place(image, INPUTS["wet_source"], 82, 333, 845, 504)
    place(image, INPUTS["dry_source"], 998, 333, 841, 504)
    label(d, 82, 853, "UNCHANGED corrected r01 renderer photo | graphite, white fittings, real step", 19, False, MUTED, width=840)
    label(d, 998, 853, "UNCHANGED r01 | WC, Bone level floor, unselected basin/tub cabinet", 19, False, MUTED, width=840)
    label(d, 1915, 342, "25.400 mm original vertical step at Z +0.1016 m", 23, True, INK, width=822)
    label(d, 1915, 412, "0 of 4 North Bath4 original wet-host zones support room-only whole-polygon recoloring (worker27).", 22, False, MUTED, width=827)
    label(d, 1915, 531, "White fitting mount gaps: ~0-0.013 mm service; ~0.420 mm opposite. 9 mm tile + mortar has no demonstrated overlay depth.", 22, False, MUTED, width=827)
    label(d, 1915, 678, "Actual supplier color references | square swatches ONLY", 19, True, MUTED)
    place(image, INPUTS["clay_square_reference"], 1940, 713, 154, 154)
    place(image, INPUTS["bone_square_reference"], 2105, 713, 154, 154)
    label(d, 2271, 729, "CLAY / BONE", 21, True)
    label(d, 2271, 771, "0 certified full selected", 20, False, MUTED)
    label(d, 2271, 807, "598 x 1198 print faces", 20, False, MUTED)

    option(d, image, 59, "AS-IS / GRAPHITE", "Original saved r01 appearance; no new color",
           (GRAPHITE, GRAPHITE, GRAPHITE),
           "Unscored source baseline",
           "Continuous dark shower shell defines the current room. White fixtures contrast strongly; the 25.4 mm step and upper paint already exist.",
           "Preserve as comparison only. Not an approved wet assembly.")
    option(d, image, 973, "R04-B / ALL CLAY", "ELM Cortar Clay Soft on original wet faces",
           (CLAY, CLAY, CLAY),
           "7.225 REVISE | strongest documentary comparator",
           "One consistent mineral enclosure: clearer white fitting silhouette than Bone return; original Bone floor and pale dry zone retained.",
           "Risk: warm brown enclosure / unfinished dry zone. Not selected.")
    option(d, image, 1887, "R07 / CLAY + BONE", "Clay A service; Bone B stepped and C opposite",
           (CLAY, BONE, BONE),
           "7.075 REVISE | below the simpler R04-B",
           "Three colors/planes read as two-tone; Clay may become an isolated accent. White escutcheons may disappear against Bone.",
           "Withdraw from active advancement; document only as prior study.")

    d.line((59, 1860, W - 60, 1860), fill=LINE, width=2)
    label(d, 62, 1877, "R08 DECISION: HOLD pending owner basin/tub/bathing and dry cabinet program + qualified original finish / wet assembly + room-local mask.", 23, True, ACCENT)
    label(d, 62, 1916, "All material-zone drawings are flat analytic schematics, never simulated renders or actual tile textures. NO NEW SKU / MODEL CHANGE / SELF PASS.", 19, False, MUTED)
    image.save(OUT, optimize=True)

    receipt = {
        "artifact": OUT.name,
        "artifact_sha256": filehash(OUT),
        "pixels": [W, H],
        "bytes": OUT.stat().st_size,
        "inputs": {
            name: {"name": path.name, "sha256": filehash(path), "pixels": list(Image.open(path).size)}
            for name, path in INPUTS.items()
        },
        "original_r01_north_model_SHA256": "76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d",
        "source_images_mutated": False,
        "native_after_render": False,
        "decision": "HOLD pending owner dry-room/bathing/basin program and source-authentic physical/geometry evidence",
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print(json.dumps({"image": OUT.name, "sha256": receipt["artifact_sha256"], "bytes": receipt["bytes"], "pixels": receipt["pixels"]}))


if __name__ == "__main__":
    main()
