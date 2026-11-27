import bpy,json
s=bpy.data.scenes['01 | Phase1 Nov25 - R18 extended adjacent context']
print(json.dumps([{'name':o.name,'location_ft':[round(x*3.28084,2) for x in o.location],'rotation':[round(x,3) for x in o.rotation_euler],'lens':o.data.lens,'type':o.data.type,'collection':[c.name for c in o.users_collection]} for o in s.objects if o.type=='CAMERA'],indent=2))
