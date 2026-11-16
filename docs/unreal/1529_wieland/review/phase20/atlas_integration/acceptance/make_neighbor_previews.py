"""Make small inspection previews from existing local PNGs, no scene access."""
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[3]
N = DOCS / "review/phase20/nearby_detail/neighbours"
FILES = [
    N/"south_features_review/1525_roof_features_realtime.0000.png",
    N/"1525_lot_side_full_realtime.0000.png",
    N/"1533_lot_side_full_realtime.0000.png",
    N/"refit_review/1533_roofXY_neutral_realtime.0000.png",
    N/"refit_review/1533_roofXY_grazing_realtime.0000.png",
]

out = HERE/"neighbor_previews"
out.mkdir(exist_ok=True)
for p in FILES:
    if not p.exists():
        print("MISSING", p)
        continue
    with Image.open(p) as im:
        im.thumbnail((960, 540))
        dst=out/(p.stem+".jpg")
        im.convert("RGB").save(dst,quality=82)
        print(dst)
