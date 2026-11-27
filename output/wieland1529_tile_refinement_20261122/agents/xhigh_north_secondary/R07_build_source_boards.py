"""Compose honest R07 source-image boards and measured model-only diagrams.

No source photograph, Blender model, factory asset or old output is modified.
All images are saved beside this script with the R07 prefix. Diagram color is
illustrative; do not treat it as a sampled tile/paint measurement or an after render.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

OWN = Path(__file__).resolve().parent
TASK = OWN.parents[1]
REPO = TASK.parents[1]
BASE = REPO / 'output' / 'wieland_bathroom_continuation_20261122' / 'native' / 'delivery' / 'review'
EVID = TASK / 'agents' / 'north_secondary' / 'evidence'
WET = BASE / 'renders' / 'North' / 'North-Bath-2-shower.jpg'
VANITY = BASE / 'renders-r02' / 'North' / 'North-Bath-2-vanity.jpg'
CHALK = EVID / 'elm_cozy_chalk_review.jpg'
CHELSEA = OWN / 'R07_CHELSEA_GRAY_BM_OFFICIAL_REFERENCE.jpg'

EXPECTED = {
    str(WET): '397c12c39d5e576e2d44e1ae9efbf7e70964ed8e2ec24982b8e00a38c191d5c3',
    str(VANITY): '56bcd6be4324a90da21c07d5863b4fbbe78bd0a26e66b8cad515e77539e666de',
    str(CHALK): 'a15fdfd5cc8cc6c0fcaf01cbafa0c386a50108f8dcdc9e2520a96e6732e6cf47',
}

BG = '#F6F5F1'
INK = '#27312F'
MUTED = '#636B66'
EDGE = '#C7CCC6'
DARK = '#77776F'  # diagrammatic mid-grey; NOT official color measurement
PALE = '#E1DED3'  # diagrammatic Chalk; NOT an actual face texture
ACC = '#536F69'
WARN = '#A45738'
WHITE = '#FFFFFF'


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1048576), b''):
            h.update(chunk)
    return h.hexdigest()


def font(sz: int, bold: bool = False):
    names = ['C:/Windows/Fonts/segoeuib.ttf', 'C:/Windows/Fonts/arialbd.ttf'] if bold else ['C:/Windows/Fonts/segoeui.ttf', 'C:/Windows/Fonts/arial.ttf']
    for name in names:
        if Path(name).is_file():
            return ImageFont.truetype(name, sz)
    return ImageFont.load_default(size=sz)


def textlines(d, s, x, y, width, sz=22, color=INK, bold=False, maxlines=None, leading=1.36):
    f = font(sz, bold)
    words = s.split()
    lines = []
    current = ''
    for word in words:
        candidate = (current + ' ' + word).strip()
        if current and d.textlength(candidate, font=f) > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    if maxlines is not None and len(lines) > maxlines:
        raise ValueError('Layout text overflow: ' + s[:90])
    for line in lines:
        d.text((x, y), line, font=f, fill=color)
        y += int(sz * leading)
    return y


def fit_image(dst, path, x, y, w, h):
    with Image.open(path) as src:
        source = src.convert('RGB')
        contained = ImageOps.contain(source, (w, h), Image.Resampling.LANCZOS)
        dst.paste(contained, (x + (w - contained.width)//2, y + (h - contained.height)//2))


def sheet(title, subtitle):
    im = Image.new('RGB', (2200, 1520), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 2200, 12), fill=ACC)
    d.text((65, 34), '1529 N WIELAND   /   NORTH SECONDARY BATH 2', font=font(23, True), fill=ACC)
    d.text((65, 78), title, font=font(49, True), fill=INK)
    d.text((65, 148), subtitle, font=font(20), fill=MUTED)
    d.text((1670, 53), 'R07  /  22 NOV 2026', font=font(24, True), fill=ACC)
    d.text((1670, 88), 'SOURCE-BASED / UNRENDERED', font=font(20), fill=WARN)
    d.line((65, 203, 2130, 203), fill=EDGE, width=2)
    return im, d


def material_sheet():
    im, d = sheet('Chalk wet room / Chelsea Gray vanity', 'Two real finish families; existing room and fixtures are preserved')
    d.text((68, 230), 'ORIGINAL R01 SOURCE VIEWS — NO RECOLORED PIXELS', font=font(24, True), fill=MUTED)
    fit_image(im, WET, 67, 280, 895, 525)
    fit_image(im, VANITY, 1015, 280, 895, 525)
    d.text((66, 825), 'Original shower / copper niche + existing chrome controls', font=font(21), fill=MUTED)
    d.text((1015, 825), 'Original dry vanity / white compact cabinet and basin', font=font(21), fill=MUTED)

    d.line((65, 886, 2130, 886), fill=EDGE, width=2)
    d.text((65, 910), 'SUPPLIER MATERIAL REFERENCE — NOT CALIBRATED PRODUCT FACES', font=font(24, True), fill=MUTED)
    d.rectangle((65, 967, 1028, 1260), fill=WHITE)
    d.rectangle((1115, 967, 2128, 1260), fill=WHITE)
    fit_image(im, CHALK, 80, 988, 530, 230)
    fit_image(im, CHELSEA, 1127, 980, 240, 256)
    d.text((635, 990), 'WET  /  Cozy Chalk Natural', font=font(27, True), fill=INK)
    textlines(d, 'ELM 05216 / 05216A crosswalk HOLD. Nominal 60x120 porcelain, 9.5mm catalogue; selected actual work size and full factory face set absent.', 635, 1040, 360, 19, color=MUTED, maxlines=5)
    d.text((1392, 990), 'DRY  /  Chelsea Gray HC-168', font=font(26, True), fill=INK)
    textlines(d, 'Benjamin Moore Aura Bath & Spa Matte. LRV 23.33. Photograph is an official staged-room reference, NOT a calibrated paint chip. Dry-only application.', 1392, 1040, 704, 20, color=MUTED, maxlines=5)

    d.line((65, 1308, 2130, 1308), fill=EDGE, width=2)
    d.text((65, 1334), 'RETAINED PHYSICAL PALETTE', font=font(22, True), fill=ACC)
    textlines(d, 'Original white basin, white compact vanity, chrome shower and faucet, original tub and glazing, Clay Soft 12x24 level floor, original mirror/light positions.', 65, 1374, 1490, 20, color=INK, maxlines=3)
    d.text((1615, 1334), 'CRITICAL HOLD', font=font(22, True), fill=WARN)
    textlines(d, 'Ecostat +74.8mm beyond cap; wet sill fall; host mask; tub identity; sample faces.', 1615, 1374, 500, 19, color=WARN, maxlines=3)
    path = OWN / 'R07_NORTH_BATH2_MATERIAL_COLLAGE.png'
    im.save(path, optimize=True)
    return path


def elevation_sheet():
    im, d = sheet('Room-only wall masks and original datums', 'Source geometry with conditional wet/dry boundary; analytical elevation only')
    d.text((65, 233), 'IFC12459687  /  ORIGINAL SHARED CONTROLS + VANITY HOST', font=font(24, True), fill=MUTED)
    d.text((65, 272), 'Original faces 0/1 BOTH extend past Bath2 Y/Z — WHOLE-POLYGON SWAP STOP', font=font(22, True), fill=WARN)

    sx, sy, length, height = 170, 370, 1380, 600
    dry_mm = 1389.108383
    wet_mm = 844.551087
    full_mm = dry_mm + wet_mm
    sd = round(length * dry_mm/full_mm)
    d.rectangle((sx, sy, sx+sd, sy+height), fill=DARK, outline=INK, width=3)
    d.rectangle((sx+sd, sy, sx+length, sy+height), fill=PALE, outline=INK, width=3)
    d.line((sx+sd, sy-35, sx+sd, sy+height+22), fill=WARN, width=4)
    d.text((sx+35, sy+32), 'DRY PAINT', font=font(27, True), fill=WHITE)
    d.text((sx+35, sy+72), 'Chelsea Gray HC-168', font=font(22), fill=WHITE)
    d.text((sx+sd+40, sy+32), 'WET TILE', font=font(27, True), fill=INK)
    d.text((sx+sd+40, sy+72), 'Cozy Chalk Natural', font=font(22), fill=INK)
    # Fixed source objects are schematic silhouettes, not newly drawn model solids.
    d.rectangle((sx+103, sy+368, sx+480, sy+579), fill='#EDEFEA', outline=INK, width=3)
    d.ellipse((sx+237, sy+395, sx+352, sy+465), fill=WHITE, outline=EDGE, width=3)
    d.text((sx+112, sy+523), 'original white vanity', font=font(20, True), fill=INK)
    # Fixture center marks derived from documented immutable source setout Y/Z
    def fixture(world_y, world_z, label, dy=0):
        px = sx + int((world_y-20.188000)/full_mm * length * 1000)
        py = sy + height - int((world_z-5.283199787)/2.8198 * height)
        d.ellipse((px-8, py-8, px+8, py+8), fill=WARN)
        d.text((px+14, py+dy-18), label, font=font(17, True), fill=INK)
    fixture(22.016799927, 6.375199795, 'diverter')
    fixture(22.013999939, 7.315000057, 'shower arm')
    fixture(22.296201706, 6.578400135, 'handshower', 20)
    fixture(22.015270233, 5.867199898, 'tub filler')
    d.text((sx+50, sy+height+32), 'Dry ≈1389.108 mm (planning only)', font=font(21), fill=MUTED)
    d.text((sx+sd+20, sy+height+32), 'Wet ≈844.551 mm', font=font(21), fill=MUTED)
    d.text((sx+sd-134, sy-69), 'Y21.577108 m | proposed transition', font=font(21, True), fill=WARN)
    d.text((sx+50, sy-29), 'Y20.188 m / approx dry start', font=font(18), fill=MUTED)
    d.text((sx+sd+275, sy-29), 'Y22.421659 m / real back corner', font=font(18), fill=MUTED)
    textlines(d, 'World Z study envelope 5.2832 to 8.1030m is approximate planning, NOT the finished ceiling or field tile extent. Paint has no tile grout. Wet vertical tile joint/cuts wait for actual Cozy work size, fixture bores and substrate.', 65, 1045, 1530, 20, color=MUTED, maxlines=3)

    d.line((1635, 235, 1635, 1200), fill=EDGE, width=2)
    x = 1670
    d.text((x, 238), 'OTHER REAL NATIVE PLANES', font=font(22, True), fill=ACC)
    d.rectangle((x+12, 314, x+434, 382), fill=PALE, outline=INK, width=2)
    d.rectangle((x+105, 350, x+338, 397), fill=PALE, outline=INK, width=2)
    d.text((x+10, 418), 'BACK WALL + NICHE', font=font(21, True), fill=INK)
    textlines(d, 'Front Y22.421659m; rear Y22.510559m. Niche height457.200mm, depth88.900mm. Same Chalk, no stripe.', x+10, 456, 460, 19, maxlines=5)
    d.line((x+10, 680, x+460, 680), fill=ACC, width=3)
    d.text((x+12, 713), 'TRUE 48in DATUM', font=font(21, True), fill=INK)
    d.text((x+12, 755), 'Niche sill and low cap:', font=font(19), fill=MUTED)
    d.text((x+12, 787), 'Z6.502399921 m', font=font(23, True), fill=ACC)
    d.rectangle((x+16, 878, x+125, 959), fill=PALE, outline=INK, width=2)
    d.line((x+8, 878, x+135, 878), fill=INK, width=3)
    d.rectangle((x+61, 822, x+82, 926), fill='#C8C9C6', outline=INK, width=2)
    d.text((x+149, 853), 'Ecostat top +74.8mm', font=font(20, True), fill=WARN)
    textlines(d, 'Original plate crosses cap. Existing upper support unknown; no new support, raised wall or trim is shown.', x+149, 890, 307, 17, color=MUTED, maxlines=4)

    d.line((65, 1244, 2130, 1244), fill=EDGE, width=2)
    d.text((65, 1275), 'REQUIRED NATIVE MASK, IF PRIME LATER AUTHORIZES DIAGNOSTIC', font=font(24, True), fill=INK)
    textlines(d, 'Only original IFC12459687 faces0/1, facing -X, with separately proven position/normal and room-visible Y/Z clipping; screen out upper ceiling, entrance/adjacent rooms, door, cabinet, mirror and glass. Preserve independently attributed back/niche/low-cap faces. Worker24 verified whole-triangle color spill: NO native candidate without positive source room-only mask and unchanged-light camera parity.', 65, 1320, 2080, 20, maxlines=4)
    path = OWN / 'R07_NORTH_BATH2_ELEVATION_MASK.png'
    im.save(path, optimize=True)
    return path


def main():
    for name, expected in EXPECTED.items():
        actual = digest(Path(name))
        if actual != expected:
            raise ValueError('Immutable input hash mismatch: ' + name)
    if not CHELSEA.is_file():
        raise FileNotFoundError(str(CHELSEA))
    outputs = [material_sheet(), elevation_sheet()]
    receipt = {
        'design': 'N2-R07-D',
        'status': 'EDITORIAL SOURCE IMAGES AND SCHEMATIC ELEVATION ONLY; NO NATIVE AFTER IMAGE',
        'source_blend_sha256': '76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d',
        'verified_original_sources': EXPECTED,
        'official_chelsea_gray_lifestyle_reference': {
            'file': CHELSEA.name,
            'url': 'https://media.benjaminmoore.com/WebServices/prod/cdp/392x490/neutral-paint-239-chelsea-gray-HC-168-rgb.jpg',
            'sha256': digest(CHELSEA),
            'calibrated_color_chip': False,
        },
        'outputs': [{'file': p.name, 'sha256': digest(p), 'size': [2200, 1520]} for p in outputs],
        'native_room_only_mask_verified': False,
        'wet_installation_verified': False,
        'selected_size_multiface_verified': False,
        'independent_g2_g3_reviewed': False,
    }
    (OWN / 'R07_NORTH_BATH2_PROVENANCE.json').write_text(json.dumps(receipt, indent=2),encoding='utf8')
    print(json.dumps({'baseline_verified':3, 'outputs': receipt['outputs']}, indent=2))


if __name__ == '__main__':
    main()
