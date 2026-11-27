import bpy,json
s=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']
rows=[]
for o in s.objects:
 if any(k in o.name.lower() for k in ['tree','canopy','vegetation','shrub','plant']):
  rows.append({'name':o.name,'type':o.type,'collections':[c.name for c in o.users_collection],'props':{k:o[k] for k in o.keys() if k!='_RNA_UI'}})
print(json.dumps(rows,indent=2,default=str))
