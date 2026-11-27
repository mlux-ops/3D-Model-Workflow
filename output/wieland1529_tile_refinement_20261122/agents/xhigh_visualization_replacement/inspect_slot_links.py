import bpy
name='Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Parametric_17830__1__2_3'
obj=bpy.data.objects[name]
for i,slot in enumerate(obj.material_slots):
    print('SOURCE_SLOT',i,'link=',slot.link,'effective=',slot.material.name if slot.material else None,
          'meshMaterial=',obj.data.materials[i].name if obj.data.materials[i] else None,flush=True)
print('SOURCE_MESH_USERS',obj.data.users,flush=True)
