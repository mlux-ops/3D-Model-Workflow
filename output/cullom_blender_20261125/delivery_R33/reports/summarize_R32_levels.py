import json
p=r'E:\Claude\3D-Model-Workflow\output\cullom_blender_20261125\inspection_R32_source_sync_20261126\R32_NATIVE_GEOMETRY_SUMMARY.json'
d=json.load(open(p,encoding='utf-8-sig'))
print('REVISION',d.get('revision'),'SCENES',d.get('scenes'),'OBJECTS',d.get('objects'))
for k,v in d.get('floors',{}).items():
 print('\nFLOOR',k)
 for cat,c in v.get('categories',{}).items():
  b=c.get('bounds',{}); print(cat,'min',b.get('min_m'),'max',b.get('max_m'),'size_ft',b.get('size_ft'),'count',c.get('count'))
