import bpy,json
from collections import Counter
from pathlib import Path
p=Path(bpy.data.filepath); base=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']
def walk(c,d=0):
 out=[]
 for x in c.children:
  out.append({'name':x.name,'objects':len(x.objects),'all_objects':len(x.all_objects),'depth':d+1,'children':[y.name for y in x.children]})
  out.extend(walk(x,d+1))
 return out
print('COLLECTIONS',json.dumps(walk(base.collection),indent=2))
print('CAMERAS',json.dumps([{'name':o.name,'location':list(o.location),'rotation':list(o.rotation_euler),'lens':o.data.lens,'type':o.data.type} for o in base.objects if o.type=='CAMERA'],indent=2))
print('OBJECT TYPES',Counter(o.type for o in base.objects))
print('ROOM-LIKE OBJECTS',json.dumps([{'name':o.name,'type':o.type,'collection':[c.name for c in o.users_collection],'props':{k:o[k] for k in o.keys() if k not in ['_RNA_UI']}} for o in base.objects if any(k in o.name.lower() for k in ['kitchen','bedroom','bath','living','dining','closet','powder','room'])][:120],indent=2,default=str))
