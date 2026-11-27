import requests,pathlib,json,hashlib
from PIL import Image
from io import BytesIO
P=pathlib.Path(__file__).resolve().parent;O=P/'delivery_CONTEXT_R05';I=O/'address_photos';I.mkdir(parents=True,exist_ok=True)
sources={
'G0.4_Block_Survey.pdf':'https://sdmntpreastus3.oaiusercontent.com/files/00000000-fbc4-8212-ba32-414421ead5bc/raw?se=2026-11-25T21%3A04%3A22Z&sp=r&sv=2026-06-06&sr=b&scid=a949fa85-046f-552d-b799-d62ef70e2ea0&skoid=9b9c502c-68d7-438f-bea0-600feb684c90&sktid=a48cca56-e6da-484e-a814-9c849652bcb3&skt=2026-11-25T13%3A50%3A31Z&ske=2026-11-26T13%3A50%3A31Z&sks=b&skv=2026-06-06&sig=g/%2BkPwD%2BqSE4AgNBjemIGhq8DsDCY4DkUklRA7InjWo%3D',
'2304_Realtor_01.webp':'https://ap.rdcpix.com/1118204443/0452062cd9ac0674e5468de213d655e5l-m0rd-w1280_h960.webp',
'2304_Realtor_02.webp':'https://ap.rdcpix.com/384314406/0452062cd9ac0674e5468de213d655e5l-m1rd-w960_h720.webp',
'2306_Redfin_01.jpg':'https://ssl.cdn-redfin.com/photo/68/bigphoto/138/07645138_3.jpg',
'2306_Redfin_02.jpg':'https://ssl.cdn-redfin.com/photo/68/mbphotov3/138/genMid.07645138_2_1.jpg',
'2306_Redfin_03.jpg':'https://ssl.cdn-redfin.com/photo/68/mbphotov3/138/genMid.07645138_8_1.jpg',
'2306_Redfin_04.jpg':'https://ssl.cdn-redfin.com/photo/68/mbphotov3/138/genMid.07645138_4_1.jpg',
'2306_Redfin_05.jpg':'https://ssl.cdn-redfin.com/photo/68/mbphotov3/138/genMid.07645138_6_1.jpg',
'2306_Redfin_06.jpg':'https://ssl.cdn-redfin.com/photo/68/mbphotov3/138/genMid.07645138_1_1.jpg',
'2308_Redfin_01.jpg':'https://ssl.cdn-redfin.com/photo/68/bigphoto/639/08931639_3.jpg',
'2308_Redfin_02.jpg':'https://ssl.cdn-redfin.com/photo/68/mbphotov3/639/genMid.08931639_3_2.jpg',
'2308_Redfin_03.jpg':'https://ssl.cdn-redfin.com/photo/68/mbphotov3/639/genMid.08931639_9_2.jpg',
'2308_Redfin_04.jpg':'https://ssl.cdn-redfin.com/photo/68/mbphotov3/639/genMid.08931639_4_2.jpg',
'2308_Redfin_05.jpg':'https://ssl.cdn-redfin.com/photo/68/mbphotov3/639/genMid.08931639_7_2.jpg',
'2308_Redfin_06.jpg':'https://ssl.cdn-redfin.com/photo/68/mbphotov3/639/genMid.08931639_1_2.jpg',
'2308_Redfin_07.jpg':'https://ssl.cdn-redfin.com/photo/68/mbphotov3/639/genMid.08931639_6_2.jpg',
'4310_Oakley_StreetView.jpg':'https://maps.googleapis.com/maps/api/streetview?channel=mb-pdp-publicrecord&key=AIzaSyCYdhC4WGiwjUA8uZOKo_48q0U31RFEEl8&location=4310+N+Oakley+Ave+%232%2C+Chicago%2C+IL+60618&signature=M54mI4SCv99U4AM7V3gQFx7bm8c%3D&size=1072x488&source=outdoor'
}
headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/157 Safari/537.36','Referer':'https://www.redfin.com/'}
out=[]
for n,u in sources.items():
 try:
  r=requests.get(u,headers=headers,timeout=(20,90));r.raise_for_status();b=r.content
  ext=I/n
  ext.write_bytes(b)
  info={'file':n,'url':u,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'status':r.status_code,'content_type':r.headers.get('content-type')}
  if n.lower().endswith(('.jpg','.jpeg','.webp','.png')):
   try:
    im=Image.open(BytesIO(b));info.update({'width':im.width,'height':im.height,'format':im.format})
   except Exception as e:info['image_error']=str(e)
  out.append(info);print(info,flush=True)
 except Exception as e:
  out.append({'file':n,'url':u,'error':str(e)});print(n,'FAILED',str(e),flush=True)
(O/'address_photo_retrieval.json').write_text(json.dumps(out,indent=2))
# Extract survey page images if fitz is installed
try:
 import fitz
 pdf=fitz.open(I/'G0.4_Block_Survey.pdf')
 print('SURVEY pages',len(pdf),[(i+1,p.rect.width,p.rect.height) for i,p in enumerate(pdf)],flush=True)
 for i in range(min(4,len(pdf))):
  pix=pdf[i].get_pixmap(matrix=fitz.Matrix(1.5,1.5),alpha=False);pix.save(str(O/f'G0.4_page_{i+1:02d}.png'))
except Exception as e:print('PDF RENDER',str(e),flush=True)

