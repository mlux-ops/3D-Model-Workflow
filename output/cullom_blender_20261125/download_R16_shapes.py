import pathlib,requests,concurrent.futures,zipfile,json,hashlib,io
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R04';O.mkdir(exist_ok=True)
def dl(item):
 n,id=item;dst=O/(n+'.zip');u='https://data.cityofchicago.org/download/'+id+'/application/zip'
 if not dst.exists():
  with requests.get(u,stream=True,timeout=(15,90)) as r:
   r.raise_for_status()
   with (O/(n+'.part')).open('wb') as f:
    for b in r.iter_content(1024*1024):f.write(b)
  (O/(n+'.part')).rename(dst)
 with zipfile.ZipFile(dst) as z:
  print(n,dst.stat().st_size,[(i.filename,i.file_size) for i in z.infolist()],flush=True)
  for i in z.infolist():
   if i.filename.lower().endswith('.prj'):print('PRJ',z.read(i.filename).decode(errors='replace'),flush=True)
 rec={'source':u,'bytes':dst.stat().st_size,'sha256':hashlib.sha256(dst.read_bytes()).hexdigest()}
 (O/(n+'_receipt.json')).write_text(json.dumps(rec,indent=2))
with concurrent.futures.ThreadPoolExecutor(2) as ex:list(ex.map(dl,[('curb_lines','5gv8-ktcg'),('sidewalks','77cn-6x4c')]))

