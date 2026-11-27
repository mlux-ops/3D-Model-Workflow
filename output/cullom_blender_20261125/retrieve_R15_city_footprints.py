import requests,json,pathlib
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R03';O.mkdir(exist_ok=True)
B=P/'delivery_CONTEXT_R01'
a=json.loads((B/'subject_parcel.json').read_text())['features'][0]['attributes'];print('SUBJECT',a)
lat=float(a['latitude']);lon=float(a['longitude'])
box=(lat+.002,lon-.0028,lat-.002,lon+.0028)
u='https://data.cityofchicago.org/resource/syp8-uezg.json'
m=requests.get('https://data.cityofchicago.org/api/views/syp8-uezg.json',timeout=15);m.raise_for_status();j=m.json();(O/'city_footprint_metadata.json').write_text(json.dumps(j));print([(c.get('fieldName'),c.get('name')) for c in j.get('columns',[])])
r=requests.get(u,params={'$where':'within_box(the_geom, '+','.join(str(x) for x in box)+')','$limit':2000},timeout=25);print(r.status_code,len(r.content),r.text[:300]);r.raise_for_status();j=r.json();(O/'city_footprints.json').write_bytes(r.content);print('features',len(j),list(j[0]))

