import pathlib,requests,json,math,hashlib
from shapely.geometry import shape, Polygon, Point
from shapely.ops import unary_union
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R01';O.mkdir(exist_ok=True)
root='https://gis.cookcountyil.gov'
par=root+'/traditional/rest/services/parcel_current_beta/FeatureServer/0/query'
bld=root+'/traditional/rest/services/buildingFootprint_2022/MapServer/0/query'
ortho=root+'/imagery/rest/services/CookOrtho2025/ImageServer/exportImage'
def get(url,params):
 r=requests.get(url,params=params,timeout=25);r.raise_for_status();return r
def query(url,params,name):
 r=get(url,{'f':'json','outSR':3435,'returnGeometry':'true',**params})
 j=r.json();assert 'features' in j,j
 (O/name).write_bytes(r.content);return j
subject=query(par,{'where':"PIN14 = '14183010420000'",'outFields':'PIN14,street_address,latitude,longitude,OBJECTID'},'subject_parcel.json')
assert len(subject['features'])==1,subject
f=subject['features'][0];print('SUBJECT',f)
r=f['geometry']['rings'][0]; poly=Polygon(r); print('parcel area',poly.area,'mrr',list(poly.minimum_rotated_rectangle.exterior.coords))
cx,cy=poly.centroid.coords[0]
# 330 ft radius window centered on subject. Clip by exact context extents later.
env=[cx-330,cy-330,cx+330,cy+330];geom=','.join(str(v) for v in env)
for url,fields,name in [(par,'PIN14,street_address,OBJECTID','parcels.json'),(bld,'OBJECTID,Area_SQFT,Year,Ground_Z,Max_Point,Height','buildings_2022.json')]:
 j=query(url,{'where':'1=1','geometry':geom,'geometryType':'esriGeometryEnvelope','inSR':3435,'spatialRel':'esriSpatialRelIntersects','outFields':fields,'resultRecordCount':2000},name)
 print(name,len(j['features']),j.get('exceededTransferLimit'),j['features'][0]['attributes'])
# Preserve image as georeferenced primary visual basis. Extent matches 660ft square.
r=get(ortho,{'bbox':geom,'bboxSR':3435,'imageSR':3435,'size':'2048,2048','format':'jpg','f':'json'})
j=r.json();print('ORTHO',j)
assert 'href' in j,j
im=get(j['href'],{});assert im.content[:2]==b'\xff\xd8';(O/'CookCounty_2025_ortho.jpg').write_bytes(im.content)
(O/'ortho_receipt.json').write_text(json.dumps(j,indent=2))
print('SAVED',len(im.content))

