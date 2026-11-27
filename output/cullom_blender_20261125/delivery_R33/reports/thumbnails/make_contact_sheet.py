from PIL import Image, ImageDraw
from pathlib import Path
src=Path(r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\delivery_R33\renders')
out=Path(r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\delivery_R33\reports\thumbnails')
files=sorted(src.glob('*.png'))
thumbs=[]
for p in files:
    im=Image.open(p).convert('RGB')
    im.thumbnail((480,320))
    canvas=Image.new('RGB',(500,360),'white')
    canvas.paste(im,((500-im.width)//2,5))
    ImageDraw.Draw(canvas).text((10,330),p.stem,fill='black')
    canvas.save(out/(p.stem+'.jpg'),quality=85)
    thumbs.append(canvas)
cols=3
rows=(len(thumbs)+cols-1)//cols
sheet=Image.new('RGB',(cols*500,rows*360),(235,235,235))
for i,im in enumerate(thumbs):
    sheet.paste(im,((i%cols)*500,(i//cols)*360))
sheet.save(out/'R33_contact_sheet.jpg',quality=90)
print('images',len(files),'sheet',sheet.size)
