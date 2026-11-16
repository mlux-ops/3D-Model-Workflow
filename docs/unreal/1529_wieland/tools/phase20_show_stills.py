"""Compose owner-facing previews from original Phase 20 Unreal screenshots."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent.parent
MEDIA = ROOT / "review" / "phase20" / "final_extension"
SOURCES = [
    ("D1 · Path traced · 1024 samples", "D1_pathtraced.0000.png"),
    ("D2 · Penthouse", "D2_realtime.0000.png"),
    ("D3 · Penthouse", "D3_realtime.0000.png"),
    ("S2 · Streetscape", "S2_realtime.0000.png"),
    ("S3 · Streetscape", "S3_realtime.0000.png"),
    ("S6 · Streetscape", "S6_realtime.0000.png"),
]


def main():
    cols, width, height, label_h = 3, 580, 326, 34
    sheet = Image.new("RGB", (cols * width, 2 * (height + label_h)), "#f7f7f7")
    draw = ImageDraw.Draw(sheet)
    for index, (label, filename) in enumerate(SOURCES):
        path = MEDIA / "stills" / filename
        with Image.open(path) as source:
            picture = ImageOps.fit(ImageOps.exif_transpose(source).convert("RGB"),
                                   (width, height), method=Image.Resampling.LANCZOS)
        x, y = (index % cols) * width, (index // cols) * (height + label_h)
        sheet.paste(picture, (x, y + label_h))
        draw.text((x + 10, y + 9), label, fill="#121212")
    out = MEDIA / "OWNER_PHASE20_STILLS_20261115.jpg"
    sheet.save(out, quality=88, optimize=True)
    print(out, out.stat().st_size)
    for deck in ("D1", "D1S"):
        source = MEDIA / "panorama" / f"{deck}_panorama_sheet_r2.png"
        with Image.open(source) as original:
            img = ImageOps.exif_transpose(original).convert("RGB")
            img.thumbnail((1600, 1000), Image.Resampling.LANCZOS)
        small = MEDIA / f"OWNER_{deck}_SKYLINE_20261115.jpg"
        img.save(small, quality=88, optimize=True)
        print(small, small.stat().st_size)


if __name__ == "__main__":
    main()
