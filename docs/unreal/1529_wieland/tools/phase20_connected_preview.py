"""Preview already-rendered frames of the joined native walkthroughs."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

ROOT=Path(__file__).resolve().parent.parent
FRAMES=Path("D:/Wieland1529_delivery/video_paths_frames")
OUT=ROOT/"review/phase20/final_extension/CONNECTED_WALKTHROUGH_FRAME_PREVIEW.jpg"
SOURCES=(
    ("Basement_First_Second_Smooth_R01_3d384c2d", "Basement / 1", (0, 110, 220, 330)),
)

def main():
    cols=4
    width,height,bar=460,259,30
    image=Image.new("RGB",(cols*width,len(SOURCES)*(height+bar)),"white")
    draw=ImageDraw.Draw(image)
    for row,(folder,label,frames) in enumerate(SOURCES):
        for col,frame in enumerate(frames):
            p=FRAMES/folder/f"frame.{frame:04d}.png"
            if not p.exists():
                raise RuntimeError("Native frame missing: "+str(p))
            with Image.open(p) as inp:
                thumb=ImageOps.fit(ImageOps.exif_transpose(inp).convert("RGB"),(width,height),method=Image.Resampling.LANCZOS)
            x=col*width;y=row*(height+bar)
            image.paste(thumb,(x,y+bar))
            draw.text((x+8,y+8),f"{label} · native frame {frame}",fill="black")
    OUT.parent.mkdir(parents=True,exist_ok=True)
    image.save(OUT,quality=85,optimize=True)
    print(str(OUT),OUT.stat().st_size)

if __name__=="__main__":
    main()
