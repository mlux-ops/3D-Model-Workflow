import pathlib,requests,re,json,hashlib,concurrent.futures
P=pathlib.Path(__file__).parent/'manufacturer_R04'; root='https://www.totousa.com'
urls={'TOTO_AP_CT426CFG.dxf':root+'/filemanager_uploads/product_assets/CADDrawing/AD-00816_CT426CFG.dxf','TOTO_AP_CT426CFG.rfa':root+'/filemanager_uploads/product_assets/REVITModels/BM-00591_CT426CFG.rfa','TOTO_AP_SS-01515.pdf':root+'/filemanager_uploads/product_assets/SpecSheet/SS-01515_CWT426CMFG.pdf','TOTO_Aquia_SS-02061.pdf':root+'/filemanager_uploads/product_assets/SpecSheet/SS-02061_CST446CEMFGN.pdf'}
def get(q):
 n,u=q
 try:
  r=requests.get(u,timeout=12);b=r.content
  ok=r.status_code==200 and (b.startswith(b'%PDF') if n.endswith('.pdf') else (b.startswith(bytes.fromhex('d0cf11e0')) if n.endswith('.rfa') else b'ENTITIES' in b))
  if ok:(P/n).write_bytes(b)
  return dict(name=n,url=u,code=r.status_code,size=len(b),sha256=hashlib.sha256(b).hexdigest(),valid=ok)
 except Exception as e:return dict(name=n,error=str(e))
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:r=list(e.map(get,urls.items()))
(P/'refinement_retrieval_receipt.json').write_text(json.dumps(r,indent=2));print(r)

