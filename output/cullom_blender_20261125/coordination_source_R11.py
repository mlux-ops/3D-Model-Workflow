import sys,pathlib,re,json,hashlib
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P/'r04_deps'))
import ezdxf
root=pathlib.Path(r'F:\Shared drives\SHB Jobs\26-030 2300 Cullom\5-Drawings')
fs=[*list((root/'CAD Detail Test/dxf').glob('S-10[12]*.dxf')),*list((root/'PDFs/Preliminary Set 2026-11-17/Stair Details').glob('A6.*.dxf'))]
pattern=re.compile('rear stair|landing|guard|handrail|curbless|shower|recess|riser|truss|threshold|doghouse|verify|engineer',re.I)
records=[]
for f in fs:
    rec={'path':str(f),'mtime':f.stat().st_mtime,'size':f.stat().st_size}
    try:
        rec['sha256']=hashlib.sha256(f.read_bytes()).hexdigest()
        doc=ezdxf.readfile(f)
        matches=[]
        for e in doc.modelspace().query('TEXT MTEXT'):
            s=e.plain_text() if e.dxftype()=='MTEXT' else e.dxf.text
            if pattern.search(s): matches.append({'handle':e.dxf.handle,'text':s})
        rec['notes']=matches
    except Exception as e: rec['error']=repr(e)
    records.append(rec)
O=P/'delivery_R11'; O.mkdir(exist_ok=True)
(O/'R11_supplementary_source_review.json').write_text(json.dumps(records,indent=2,ensure_ascii=True),encoding='utf8')
for r in records:
    print(pathlib.Path(r['path']).name,r.get('error',r.get('sha256')))
    for n in r.get('notes',[]): print(n['handle'],n['text'].encode('ascii','replace').decode())
