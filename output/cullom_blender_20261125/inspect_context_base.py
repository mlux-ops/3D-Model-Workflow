import bpy,json
S=bpy.context.scene
print('SCENE',S.name)
for c in S.collection.children:
 print('COLLECTION',c.name,len(c.all_objects),c.hide_render,c.hide_viewport)
for o in S.objects:
 if any(s in o.name.lower() for s in ['grade','ground','backdrop','site','terrain','sun','exterior','roof enclosure','street']):
  print(o.name,o.type,tuple(round(x/.3048,2) for x in o.location),tuple(round(x/.3048,2) for x in o.dimensions),o.hide_render,[c.name for c in o.users_collection])
print('WORLD',S.world.name,S.render.engine,S.view_settings.view_transform,S.view_settings.exposure)

