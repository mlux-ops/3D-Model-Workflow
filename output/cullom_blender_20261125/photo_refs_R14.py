import requests,re,json,pathlib,concurrent.futures
from PIL import Image,ImageDraw
from io import BytesIO
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R02'
urls={
'2304_Cullom':'https://www.realtor.com/realestateandhomes-detail/2304-W-Cullom-Ave_Chicago_IL_60618_M74137-97974',
'2306_Cullom':'https://www.redfin.com/IL/Chicago/2306-W-Cullom-Ave-60618/home/13391199',
'2308_Cullom':'https://www.redfin.com/IL/Chicago/2308-W-Cullom-Ave-60618/home/13391200'}
def f(item):
 key,url=item
 try:
  r=requests.get(url,headers={'User-Agent':'Mozilla/5.0'},timeout=12);print(key,r.status_code,len(r.content))
  m=re.search(r'<meta[^>]+(?:property|name)="og:image"[^>]+content="([^"]+)"',r.text)
  if not m:m=re.search(r'<meta[^>]+content="([^"]+)"[^>]+(?:property|name)="og:image"',r.text)
  if not m:return
  u=m.group(1).replace('&amp;','&');d=requests.get(u,timeout=12);im=Image.open(BytesIO(d.content));im.thumbnail((600,450));im.convert('RGB').save(O/(key+'_reference.jpg'));return {'address':key,'source':url,'image_url':u,'note':'historical listing photo; verify identity/date visually before use'}
 except Exception as ex:print(key,str(ex)[:200])
with concurrent.futures.ThreadPoolExecutor(3) as ex: results=[r for r in ex.map(f,urls.items()) if r]
(O/'street_reference_receipts.json').write_text(json.dumps(results,indent=2))
print(results)

