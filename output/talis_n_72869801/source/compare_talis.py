"""Comparison sheets for the visual review (CPython 3 with pillow).

    python compare_talis.py

1. Side and front overlays: the page-5 72869XX1 views (orthographic, red) over the native
   Isolated Side / Isolated Front exports scaled to the drawing's mm per pixel, deck lines
   and a known horizontal reference aligned.
2. Photo sheets: render hpr10094 beside the Photo Oblique exports, each cropped to content,
   the model cut at the flange bottom (the render shows no shank), same height.
Compare proportions only; the verdict belongs to the reviewer (REVIEW.md).
"""
import os
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.normpath(os.path.join(HERE, '..'))
REF = os.path.normpath(os.path.join(RUN, '..', '..', 'references', 'talis_n_72869801'))
EV = os.path.join(RUN, 'evidence')
H = 900

# page-5 crops rendered at 8x: 2.272 px/mm, deck line at y = 1050 in both crops.
# Side crop (hruh1222_page5_72869_side_x8.png): riser axis at x = 457, spout to the left.
# Front crop (hruh1222_page5_72869_front_x8.png): riser axis at x = 168, lever to the right.
DRAW_PX_PER_MM, DRAW_DECK_Y = 2.272, 1050
SIDE_AXIS_X, FRONT_AXIS_X = 457, 168
TOTAL_MM = 305.0 + 78.0          # spout top to shank bottom (Show Mounting Shank = Yes)


def mask(im, bg=(255, 255, 255), tol=12):
    flat = flatten(im, bg)
    return ImageChops.difference(flat, Image.new('RGB', im.size, bg)).convert('L').point(lambda v: 255 if v > tol else 0)


def content_box(im):
    return mask(im).getbbox()


def flatten(im, bg=(255, 255, 255)):
    im = im.convert('RGBA')
    flat = Image.new('RGB', im.size, bg)
    flat.paste(im, mask=im.split()[3])
    return flat


def flange_bottom_row(im):
    """Row where the shank (narrow, constant width) meets the flange (wider), scanning up
    from the bottom of the content. Replaces a hand-estimated crop fraction (2026-10-23)."""
    m = mask(im)
    box = m.getbbox()
    px = m.load()

    def width(y):
        xs = [x for x in range(box[0], box[2]) if px[x, y]]
        return (xs[-1] - xs[0] + 1) if xs else 0
    h = box[3] - box[1]
    ref = sorted(width(box[3] - 1 - int(h * f)) for f in (0.03, 0.05, 0.07, 0.09))[1]
    for y in range(box[3] - 1 - int(h * 0.03), box[1], -1):
        if width(y) > 1.3 * ref:
            return y + 1
    raise RuntimeError('no flange row found above the shank')


def scaled(im):
    return im.resize((max(1, round(im.width * H / im.height)), H), Image.LANCZOS)


def font(size):
    try:
        return ImageFont.truetype('arial.ttf', size)
    except Exception:
        return ImageFont.load_default()


def sheet(name, left, right, ltitle, rtitle):
    a = scaled(flatten(left).crop(content_box(left)))
    box = content_box(right)
    cut = flange_bottom_row(right)
    b = scaled(flatten(right).crop((box[0], box[1], box[2], cut)))
    pad, top = 30, 60
    out = Image.new('RGB', (a.width + b.width + pad * 3, H + top + pad), 'white')
    out.paste(a, (pad, top))
    out.paste(b, (pad * 2 + a.width, top))
    d = ImageDraw.Draw(out)
    d.text((pad, 15), ltitle, fill='black', font=font(24))
    d.text((pad * 2 + a.width, 15), rtitle, fill='black', font=font(24))
    path = os.path.join(EV, name)
    out.save(path)
    print(path, out.size, 'model cut at row %d of %d-%d' % (cut, box[1], box[3]))


def overlay(name, drawing, export, title, anchor_x, anchor_side):
    """Scale the export so its content height is TOTAL_MM at the drawing's mm per pixel; put
    its top at 305 mm above the drawing's deck line; align one content edge to anchor_x
    (anchor_side 'left' or 'right')."""
    model = flatten(export).crop(content_box(export))
    k = DRAW_PX_PER_MM * TOTAL_MM / model.height
    model = model.resize((round(model.width * k), round(model.height * k)), Image.LANCZOS)
    draw = flatten(drawing)
    canvas = Image.new('RGB', draw.size, 'white')
    top_y = round(DRAW_DECK_Y - 305.0 * DRAW_PX_PER_MM)
    left_x = round(anchor_x) if anchor_side == 'left' else round(anchor_x) - model.width
    canvas.paste(model, (left_x, top_y))
    ink = ImageOps.invert(draw.convert('L')).point(lambda v: 255 if v > 90 else 0)
    canvas.paste(Image.new('RGB', draw.size, (220, 0, 0)), mask=ink)
    ImageDraw.Draw(canvas).text((10, 10), title, fill='black', font=font(18))
    path = os.path.join(EV, name)
    canvas.save(path)
    print(path, canvas.size, 'model scale %.3f' % k)


if __name__ == '__main__':
    # Side (+X looking -X): the rearmost point is the hub, 36 mm behind the riser axis.
    overlay('COMPARE_side_drawing_overlay.png',
            Image.open(os.path.join(REF, 'hruh1222_page5_72869_side_x8.png')),
            Image.open(os.path.join(EV, 'TalisN_Isolated - 3D View - Isolated Side.png')),
            'red: hruh1222 p.5 side view   grey: native Isolated Side, same mm/px',
            SIDE_AXIS_X + 36.0 * DRAW_PX_PER_MM, 'right')
    # Front (-Y looking +Y): the leftmost point is the round cap, 19 mm left of the riser axis.
    overlay('COMPARE_front_drawing_overlay.png',
            Image.open(os.path.join(REF, 'hruh1222_page5_72869_front_x8.png')),
            Image.open(os.path.join(EV, 'TalisN_Isolated - 3D View - Isolated Front.png')),
            'red: hruh1222 p.5 front view   grey: native Isolated Front, same mm/px',
            FRONT_AXIS_X - 19.0 * DRAW_PX_PER_MM, 'left')
    render = os.path.join(REF, 'hpr10094_product_render_72869801.png')
    sheet('COMPARE_photo_vs_revit_oblique.png', Image.open(render),
          Image.open(os.path.join(EV, 'TalisN_Isolated - 3D View - Isolated Photo Oblique Realistic.png')),
          'hansgrohe render hpr10094 (72869801)', 'Revit native, Photo Oblique Realistic (above deck)')
    sheet('COMPARE_photo_vs_revit_oblique_shaded.png', Image.open(render),
          Image.open(os.path.join(EV, 'TalisN_Isolated - 3D View - Isolated Photo Oblique.png')),
          'hansgrohe render hpr10094', 'Revit native, Photo Oblique shaded (above deck)')
