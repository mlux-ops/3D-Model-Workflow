import bpy,json
for s in bpy.data.scenes:
 if s.name.startswith('R23 |'):
  print('\nSCENE',s.name)
  def walk(l,d=0):
   print(' '*d,l.collection.name,'exclude',l.exclude,'hide',l.hide_viewport,'children',len(l.children))
   for ch in l.children:walk(ch,d+1)
  for v in s.view_layers:walk(v.layer_collection)
