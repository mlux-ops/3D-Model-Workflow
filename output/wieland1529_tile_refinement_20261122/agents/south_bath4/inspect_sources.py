"""Read-only baseline evidence and bounded public reference retrieval for worker-9."""
from pathlib import Path
import hashlib
import json
import re
import urllib.request

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[3]
OUT = ROOT / 'evidence'
OUT.mkdir(exist_ok=True)

def out_path(name):
    p = (OUT / name).resolve()
    if not p.is_relative_to(OUT.resolve()):
        raise ValueError('Output is outside assigned evidence folder')
    return p

baseline = REPO / 'output/wieland_bathroom_continuation_20261122/native/delivery/verification'
tiles = {}
for unit in ('North', 'South'):
    p = baseline / f'{unit}-final-verification-r01.json'
    data = json.loads(p.read_text(encoding='utf-8-sig'))
    tiles[unit] = {'source': str(p), 'source_sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
                   'model_sha256': data['fileSha256'], 'status': data['status'],
                   'tiles': data['tileChecks']}
out_path('baseline_tile_receipts.json').write_text(json.dumps(tiles, indent=2), encoding='utf-8')
for unit, data in tiles.items():
    for tile in data['tiles']:
        print(json.dumps({'unit':unit,'name':tile['name'],'source':tile.get('source'),
                          'users':tile.get('visibleUsers',[])}, ensure_ascii=False))

refs = {
    'cortar_catalog.pdf':'https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/67d0d31d3c0948dcbe3488bf_Cortar%20Catalog%20%281%29.pdf',
    'cortar_bone.html':'https://www.elmsurfaces.com/product/cortar-bone',
    'cortar_clay.html':'https://www.elmsurfaces.com/product/cortar-clay',
    'cortar_bone_ribbed.html':'https://www.elmsurfaces.com/product/bone-ribbed-cortar',
}
retrievals = []
for name, url in refs.items():
    try:
        req = urllib.request.Request(url, headers={'User-Agent':'Mozilla/5.0'})
        with urllib.request.urlopen(req,timeout=20) as response:
            body = response.read()
            content_type = response.headers.get('Content-Type')
        out_path(name).write_bytes(body)
        item = {'file':name,'url':url,'bytes':len(body),'content_type':content_type,
                'sha256':hashlib.sha256(body).hexdigest(),'status':'downloaded'}
        if name.endswith('.html'):
            html = body.decode('utf-8',errors='replace')
            assets = sorted(set(re.findall(r'https://[^\s\"<>]+\.(?:jpg|jpeg|png|webp)',html)))
            item['image_urls'] = [a for a in assets if not any(w in a for w in ('Plus','Logo','logo','icon','Logo'))]
        retrievals.append(item)
    except Exception as exc:
        retrievals.append({'file':name,'url':url,'status':'error','error':str(exc)})
out_path('source_retrievals.json').write_text(json.dumps(retrievals,indent=2),encoding='utf-8')
for item in retrievals:
    print(json.dumps({k:v for k,v in item.items() if k != 'image_urls'},ensure_ascii=False))
