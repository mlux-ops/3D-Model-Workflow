"""Compose real native same-view ceiling screenshots. Does not alter originals."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/"review/phase20/prime_r07_native"
IMAGES=[
 ("BEFORE | South 4F #100 | vertically imported aperture",SOURCE/"R16_CONTROL_SOUTH4F_100_UNCORRECTED_FIXED_VIEWPORT.png"),
 ("AFTER | South 4F #100 | corrected recess, -90 degree roll",SOURCE/"R16_AFTER_SOUTH4F_100_CORRECTED_FIXED_VIEWPORT.png"),
]
OUT=SOURCE/"R16_SOUTH4F_100_BEFORE_AFTER_ACTUAL_UNREAL_CONTACT.jpg"
if OUT.exists():raise RuntimeError("Contact is immutable")
W,H=900,507
canvas=Image.new("RGB",(2*W, H+44),(26,28,33))
draw=ImageDraw.Draw(canvas)
for i,(label,path) in enumerate(IMAGES):
    if not path.exists():raise FileNotFoundError(path)
    with Image.open(path) as img:
        if img.size!=(1920,1080):raise RuntimeError("Wrong native screenshot resolution")
        canvas.paste(img.convert("RGB").resize((W,H),Image.Resampling.LANCZOS),(i*W,44))
    draw.text((i*W+12,14),label,fill=(245,245,238))
canvas.save(OUT,quality=93)
print(str(OUT))
