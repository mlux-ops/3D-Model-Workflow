"""Retrieve four architect-published views for visual selection; outputs stay in this role."""
from pathlib import Path
import json
import urllib.request
from PIL import Image

OUT=Path(__file__).resolve().parent/'evidence'
references={
    'guesthouse16_view0669.jpg':'https://normcph.com/wp-content/uploads/2025/09/N0160669-kopier.jpg',
    'guesthouse16_view0710.jpg':'https://normcph.com/wp-content/uploads/2025/09/N0160710-kopier.jpg',
    'guesthouse16_view0621.jpg':'https://normcph.com/wp-content/uploads/2025/09/N0160621-kopier.jpg',
    'norm_residence_view44b.jpg':'https://normcph.com/wp-content/uploads/2026/10/Norm-Architects_Amaliegade-Office_Jonas-Bjerre-Poulsen_44B-1.jpg',
}
for name,url in references.items():
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=20) as response:
            body=response.read()
        (OUT/name).write_bytes(body)
        with Image.open(OUT/name) as img:
            img.thumbnail((800,800))
            img.convert('RGB').save(OUT/name.replace('.jpg','_preview.jpg'),quality=92)
        print(json.dumps({'file':name,'bytes':len(body),'status':'downloaded'}))
    except Exception as exc:
        print(json.dumps({'file':name,'status':'error','error':str(exc)}))
