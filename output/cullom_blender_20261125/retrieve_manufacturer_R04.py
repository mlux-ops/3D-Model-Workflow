import requests,pathlib,json,re,hashlib,concurrent.futures
P=pathlib.Path(__file__).parent/'manufacturer_R04';P.mkdir(exist_ok=True)
urls={
'K-2882-0.obj':'https://resources.kohler.com/webassets/kpna/cad/2882.obj',
'K-24010-0.obj':'https://resources.kohler.com/webassets/kpna/cad/24010.obj',
'K-1956.obj':'https://resources.kohler.com/webassets/kpna/cad/1956.obj',
'Brizo_81392.html':'https://www.brizo.com/bath/product/81392-GL',
'Brizo_Sensori.html':'https://www.brizo.com/bath/product/T66T075-GLLHP--HL6675-GL--R35000-WS',
'TOTO_AP.html':'https://www.totousa.com/ap-wall-hung-dual-flush-toilet-128-gpf-and-09-gpf-duofit'
}
def get(z):
 name,url=z
 try:
  r=requests.get(url,timeout=18,headers={'User-Agent':'Mozilla/5.0'})
  info={'name':name,'url':url,'final_url':r.url,'status':r.status_code,'content_type':r.headers.get('Content-Type'),'bytes':len(r.content),'sha256':hashlib.sha256(r.content).hexdigest()}
  if r.status_code==200 and name.endswith('.obj') and (b'\nv ' in r.content[:500000] or r.content.startswith(b'v ')):
   (P/name).write_bytes(r.content);info['valid_obj']=True;info['prefix']=r.content[:180].decode('ascii','replace')
  elif r.status_code==200 and name.endswith('.html'):
   (P/name).write_bytes(r.content)
   links=re.findall(r'[^"\'\s<>]{5,240}\.(?:obj|3ds|zip|dwg|rfa|skp|glb)(?:\?[^"\'\s<>]*)?',r.text,re.I)
   info['cad_links']=list(dict.fromkeys(links))[:30]
  else:info['prefix']=r.content[:80].decode('ascii','replace')
  return info
 except Exception as e:return {'name':name,'url':url,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:out=list(ex.map(get,urls.items()))
(P/'retrieval_receipt.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2),flush=True)

