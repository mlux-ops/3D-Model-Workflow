import requests,json,pathlib,concurrent.futures
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R04';O.mkdir(exist_ok=True)
B=P/'delivery_CONTEXT_R01';Q=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text());a=json.loads((B/'subject_parcel.json').read_text())['features'][0]['attributes'];lat=float(a['latitude']);lon=float(a['longitude']);box=(lat+.002,lon-.0028,lat-.002,lon+.0028)
def ds(id,name):
 try:
  u='https://data.cityofchicago.org/api/views/'+id+'.json';r=requests.get(u,timeout=15);r.raise_for_status();j=r.json();(O/(name+'_metadata.json')).write_text(json.dumps(j));cols=j.get('columns',[]);print(name,[(c.get('fieldName'),c.get('dataTypeName')) for c in cols],flush=True)
  geom=next((c['fieldName'] for c in cols if c.get('dataTypeName') in ('line','multiline','polygon','multipolygon','point','location')),None)
  if geom:
   r=requests.get('https://data.cityofchicago.org/resource/'+id+'.json',params={'$where':'within_box('+geom+', '+','.join(str(x) for x in box)+')','$limit':5000},timeout=30);print(name,r.status_code,len(r.content),r.text[:180],flush=True)
   if r.ok and isinstance(r.json(),list):(O/(name+'.json')).write_bytes(r.content)
 except Exception as e:print(name,str(e),flush=True)
def catalog():
 for q in ['tree inventory','street tree','curb lines','sidewalk']:
  try:
   r=requests.get('https://api.us.socrata.com/api/catalog/v1',params={'search_context':'data.cityofchicago.org','q':q,'limit':12},timeout=15).json();print(q,[(f['resource']['id'],f['resource']['name']) for f in r.get('results',[])],flush=True);(O/('catalog_'+q.replace(' ','_')+'.json')).write_text(json.dumps(r))
  except Exception as e:print(e)
with concurrent.futures.ThreadPoolExecutor(3) as ex:
 fs=[ex.submit(ds,'5gv8-ktcg','city_curb_lines'),ex.submit(ds,'6imu-meau','city_street_centerlines'),ex.submit(catalog)]
 for f in fs:f.result()

