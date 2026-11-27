import bpy, json
from pathlib import Path
root=Path(bpy.data.filepath).resolve().parent
IN=1.0/39.37007874015748
for name,delta in [("W108 | jamb L",1.5999847772553224*IN),("W108 | jamb R",-1.5999847772553224*IN)]:
    o=bpy.data.objects.get(name)
    if o is None: raise RuntimeError("Missing "+name)
    m=o.matrix_world.copy(); m.translation.x+=delta; o.matrix_world=m
    o["R19_jamb_correction_note"]="Restored to symmetric target position after idempotent component correction"
bpy.ops.wm.save_as_mainfile(filepath=str(root/"Cullom_Phase1_R19_Architectural_Coordination.blend"))
print("W108 jamb positions restored to the first-pass target symmetry")
