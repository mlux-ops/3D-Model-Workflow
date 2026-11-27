import bpy
print('SCENES')
for s in bpy.data.scenes: print(repr(s.name),len(s.objects),s.camera.name if s.camera else None)
print('COLLS')
for c in bpy.data.collections:
 if 'R33' in c.name: print(repr(c.name),len(c.objects))
