import bpy,json
s=bpy.data.scenes['R31 | Cullom street clear exterior']; v=s.view_layers[0]
def find(l,n):
 if l is None:return None
 if l.collection and l.collection.name==n:return l
 for c in l.children:
  r=find(c,n)
  if r:return r
for n in ['10 | Neighborhood context CTX-R01 - GIS and interpreted detail','08 | Vegetation - 2025 aerial canopy interpretation','05 | Distant buildings - GIS massing']:
 x=find(v.layer_collection,n); print(n, None if x is None else {'exclude':x.exclude,'hide':x.hide_viewport,'collection':x.collection.name})
for o in s.objects:
 if o.name.startswith('CTX tree canopy 01') or o.name.startswith('CTX tree canopy 65'):
  print(o.name, o.visible_get(view_layer=v),o.hide_render,[c.name for c in o.users_collection])
