from PIL import Image
from pathlib import Path
p=Path('delivery_R23/inspection')
for f in p.glob('R23_*.png'):
 im=Image.open(f).convert('RGB'); im.thumbnail((1200,840)); im.save(p/(f.stem+'_review.jpg'),quality=88,optimize=True)
 print(f.name,im.size)

