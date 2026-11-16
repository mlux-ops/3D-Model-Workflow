"""Create a small visual contact sheet from the completed owner Grade Level video.

Uses the exact original native render frames, without changing video or path.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SOURCE = Path("D:/Wieland1529_delivery/video_paths_frames/Grade_Level_a899a594")
OUTPUT = ROOT / "review/phase20/final_extension/Grade_Level_video_contact.jpg"
FRAMES = (0, 120, 240, 360, 480, 600, 720, 820)


def main():
    cell = (480, 270)
    canvas = Image.new("RGB", (cell[0] * 4, (cell[1] + 28) * 2), "white")
    draw = ImageDraw.Draw(canvas)
    for position, index in enumerate(FRAMES):
        source = SOURCE / f"frame.{index:04d}.png"
        if not source.is_file():
            raise RuntimeError(f"Missing native video frame: {source}")
        with Image.open(source) as original:
            img = ImageOps.exif_transpose(original).convert("RGB")
            img = ImageOps.fit(img, cell, method=Image.Resampling.LANCZOS)
        x = (position % 4) * cell[0]
        y = (position // 4) * (cell[1] + 28)
        canvas.paste(img, (x, y + 28))
        draw.text((x + 12, y + 7), f"Grade Level / frame {index:04d}", fill="black")
    OUTPUT.parent.mkdir(exist_ok=True, parents=True)
    canvas.save(OUTPUT, quality=87, optimize=True)
    print(str(OUTPUT), OUTPUT.stat().st_size)


if __name__ == "__main__":
    main()
