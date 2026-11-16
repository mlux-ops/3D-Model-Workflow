"""Make small, internal native Unreal review thumbnails for quick QA.

Only uses screenshots already rendered by Unreal. Never copies private atlas photos.
"""
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "review/phase20/nearby_detail/neighbours"
DEST = Path(__file__).resolve().parent / "previews"
FILES = (
    "1525_street_realtime.0000.png",
    "1525_roof_clear_realtime.0000.png",
    "1533_street_realtime.0000.png",
    "1533_roof_repaired_saved_realtime.0000.png",
)

def main():
    DEST.mkdir(exist_ok=True)
    for filename in FILES:
        path = SRC / filename
        with Image.open(path) as original:
            rendered = ImageOps.exif_transpose(original).convert("RGB")
            rendered.thumbnail((960, 540), Image.Resampling.LANCZOS)
            out = DEST / filename.replace(".0000.png", ".jpg")
            rendered.save(out, quality=78, optimize=True)
            print(out, rendered.size, out.stat().st_size)
    newer = Path(__file__).resolve().parent / "pilot_postfix/1533_roof_post_xy_atlas_pilot_realtime.0000.png"
    if newer.exists():
        with Image.open(newer) as original:
            rendered = ImageOps.exif_transpose(original).convert("RGB")
            rendered.thumbnail((960, 540), Image.Resampling.LANCZOS)
            out = DEST / "1533_roof_post_xy_atlas_pilot.jpg"
            rendered.save(out, quality=80, optimize=True)
            print(out, rendered.size, out.stat().st_size)
    street = Path(__file__).resolve().parent / "pilot_postfix/1448_street_pre_copy_realtime.0000.png"
    if street.exists():
        with Image.open(street) as original:
            rendered = ImageOps.exif_transpose(original).convert("RGB")
            rendered.thumbnail((960, 540), Image.Resampling.LANCZOS)
            out = DEST / "1448_street_pre_copy.jpg"
            rendered.save(out, quality=80, optimize=True)
            print(out, rendered.size, out.stat().st_size)

if __name__ == "__main__":
    main()
