"""Quick contact sheet from real Unreal movie frames already written to disk."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parent.parent
FRAMES = Path("D:/Wieland1529_delivery/video_paths_frames")
OUT = ROOT / "review/phase20/final_extension/OWNER_VIDEO_FRAMES_PREVIEW_WITH_THIRD_FLOOR_20261115.jpg"
CLIPS = (
    ("Grade Level", "Grade_Level_a899a594", (0, 480)),
    ("Roof Deck", "Roof_Deck_51dd5f95", (0, 250)),
    ("Basement Tour", "Basement_Tour_f1bd361a", (0, 380)),
    ("First Floor", "First_Floor_12ce810c", (0, 840)),
    ("Third Floor", "Third_Floor_1b4db80f", (0, 420)),
)


def main():
    width, height, bar = 610, 344, 30
    target = Image.new("RGB", (width * 2, (height + bar) * len(CLIPS)), "#ffffff")
    draw = ImageDraw.Draw(target)
    for row, (label, folder, frameids) in enumerate(CLIPS):
        for col, frameid in enumerate(frameids):
            source = FRAMES / folder / f"frame.{frameid:04d}.png"
            if not source.exists():
                raise RuntimeError(f"Original native frame is unavailable: {source}")
            with Image.open(source) as original:
                image = ImageOps.fit(ImageOps.exif_transpose(original).convert("RGB"),
                                     (width, height), method=Image.Resampling.LANCZOS)
            x, y = col * width, row * (height + bar)
            target.paste(image, (x, y + bar))
            draw.text((x + 9, y + 8), f"{label} · frame {frameid:04d}", fill="#111111")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    target.save(OUT, quality=86, optimize=True)
    print(OUT, OUT.stat().st_size)


if __name__ == "__main__":
    main()
