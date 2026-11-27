import requests,json,pathlib,concurrent.futures,io,hashlib
from PIL import Image
import numpy as np
P=pathlib.Path(__file__).resolve().parent; B=P/'delivery_CONTEXT_R01'; O=P/'delivery_CONTEXT_R02';O.mkdir(exist_ok=True)
j=json.loads((B/'CONTEXT_GEOMETRY_R01.json').read_text());e=j['registration']['extent_epsg3435'];bbox=','.join(str(e[k]) for k in ['xmin','ymin','xmax','ymax'])
def get(u,params):
 r=requests.get(u,params=params,timeout=50);r.raise_for_status();return r
def raster(name,url,params):
 try:
  meta=get(url,{'f':'json'}).json(); (O/(name+'_metadata.json')).write_text(json.dumps(meta,indent=2))
  print(name,'metadata',meta.get('spatialReference'),meta.get('pixelSizeX'),meta.get('pixelType'),flush=True)
  q=get(url+'/exportImage',{'bbox':bbox,'size':'660,660','format':'tiff','pixelType':'F32','f':'json','bboxSR':3435,'imageSR':3435,**params}).json()
  if 'href' not in q:print(name,'error',q,flush=True);return
  data=get(q['href'],{}).content
  im=Image.open(io.BytesIO(data));a=np.array(im)
  print(name,'pixels',im.size,im.mode,a.shape,np.nanpercentile(a,[0,1,50,99,100]),'extent',q.get('extent'),flush=True)
  if a.ndim!=2 or a.shape!=(660,660) or not 570<float(np.nanmedian(a))<640:return
  (O/(name+'.tif')).write_bytes(data); (O/(name+'_receipt.json')).write_text(json.dumps(q,indent=2))
 except Exception as ex:print(name,type(ex).__name__,str(ex)[:500],flush=True)
def parcels():
 try:
  pins=[p['pin'] for p in j['parcels'] if p['pin']]
  u='https://gis.cookcountyil.gov/traditional/rest/services/parcel_current_beta/FeatureServer/0/query'
  f=get(u,{'where':'PIN14 in ('+','.join(repr(p) for p in pins)+')','outFields':'PIN14,street_address,BLDGAGE,bldg_const_desc,historical_photo_link,oblique_link,BCONST,BLDGSQFT','returnGeometry':'false','f':'json'}).json()
  (O/'parcel_characteristics.json').write_text(json.dumps(f,indent=2));print('PARCEL characteristics',len(f.get('features',[])),[x['attributes'] for x in f.get('features',[]) if x['attributes'].get('street_address','').startswith(('2304 W','2306 W','4310 N'))],flush=True)
 except Exception as ex:print('parcels error',ex,flush=True)
with concurrent.futures.ThreadPoolExecutor(4) as ex:
 jobs=[ex.submit(raster,'DTM2022','https://data.isgs.illinois.edu/arcgis/rest/services/Elevation/IL_Cook_DTM_2022/ImageServer',{}),ex.submit(raster,'DSM2022','https://data.isgs.illinois.edu/arcgis/rest/services/Elevation/IL_Cook_DSM_2022/ImageServer',{}),ex.submit(raster,'CookDEM2022','https://gis.cookcountyil.gov/imagery/rest/services/DEM2022/ImageServer',{'bboxSR':'','imageSR':''}),ex.submit(parcels)]
 for f in jobs:f.result()

