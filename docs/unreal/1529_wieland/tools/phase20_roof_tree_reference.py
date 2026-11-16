"""Scale five original panorama frames for tree identification (read-only)."""
from pathlib import Path
from PIL import Image, ImageOps, ImageDraw

root=Path(__file__).resolve().parent.parent
src=root/"review/phase20/final_extension/panorama"
frames=[("D1_y-090.0000.png","-90"),("D1_y-060.0000.png","-60"),
        ("D1_y-030.0000.png","-30"),("D1_y+000.0000.png","0"),
        ("D1_y+030.0000.png","+30")]
tw,th=750,422
out=Image.new("RGB",(tw*2,(th+30)*3),"white")
draw=ImageDraw.Draw(out)
for k,(fn,yaw) in enumerate(frames):
    with Image.open(src/fn) as im:
        view=ImageOps.fit(im.convert("RGB"),(tw,th),method=Image.Resampling.LANCZOS)
    x,y=(k%2)*tw,(k//2)*(th+30)
    out.paste(view,(x,y+30))
    draw.text((x+12,y+8),f"Roof D1 camera yaw {yaw} degrees",fill="black")
dest=root/"review/phase20/final_extension/D1_tree_reference_contact.jpg"
out.save(dest,quality=86,optimize=True)
print(str(dest),dest.stat().st_size)
