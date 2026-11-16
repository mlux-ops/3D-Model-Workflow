"""Prepare explicitly diagnostic thumbnails from native Unreal connected-route frames.

No path modification, editor call, or source PNG overwrite. R01 is not accepted
for final video release until the stair passages have been corrected/verified.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FRAMES = Path('D:/Wieland1529_delivery/video_paths_frames')
DEST = ROOT / 'delivery/stills/CONNECTED_R01_NATIVE_FRAME_STILLBOARD.jpg'
FIRST = 'Basement_First_Second_Smooth_R01_3d384c2d'
FRAME_NUMBERS = (330, 1100, 1600, 2240, 3190, 3970)

def main():
    width, height, band = 640, 360, 38
    sheet = Image.new('RGB', (3 * width, 2 * (height + band)), '#f4f4f4')
    draw = ImageDraw.Draw(sheet)
    for i, num in enumerate(FRAME_NUMBERS):
        source = FRAMES / FIRST / f'frame.{num:04d}.png'
        if not source.is_file():
            raise RuntimeError(f'Unreal source frame not ready: {source}')
        with Image.open(source) as im:
            thumb = ImageOps.fit(im.convert('RGB'), (width, height), Image.Resampling.LANCZOS)
        x, y = (i % 3) * width, (i // 3) * (height + band)
        sheet.paste(thumb, (x, y + band))
        draw.text((x + 12, y + 11), f'RENDERED IN UE5.9 / R01 DIAGNOSTIC / frame {num} / {num/30:.1f}s', fill='#222222')
    DEST.parent.mkdir(parents=True, exist_ok=True)
    if DEST.exists():
        raise RuntimeError(f'Preserve existing stillboard; use another revision: {DEST}')
    sheet.save(DEST, quality=91, optimize=True)
    print(DEST, DEST.stat().st_size)

if __name__ == '__main__':
    main()
