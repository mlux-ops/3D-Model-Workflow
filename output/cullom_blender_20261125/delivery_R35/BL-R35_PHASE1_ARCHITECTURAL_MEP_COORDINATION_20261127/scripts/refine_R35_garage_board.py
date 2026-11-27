import bpy,os,hashlib
from mathutils import Vector
blend=bpy.data.filepath; scene=bpy.data.scenes['R35 | Phase 2 garage structural and fire coordination - schematic only']
data={
'R35 | Garage coordination title':('2300 W CULLOM - PHASE 2 GARAGE STRUCTURAL / FIRE COORDINATION',(-7.4,0,7.0),0.34),
'R35 | Garage coordination status':('OPTIONS A + B UNSELECTED  |  SCHEMATIC / PRELIMINARY / NOT FOR CONSTRUCTION',(-7.4,0,6.45),0.19),
'R35 | Option A heading':('OPTION A - ONE CAR',(-7.3,0,5.55),0.25),
'R35 | Option A dimensions':('12 ft x 20 ft = 240 SF\nOakley-side strategy location',(-7.3,0,5.10),0.16),
'R35 | Option A coordination':('8 in CMU concept: wall thickness only.\nNo bond beam, grout, bars, footing or lintel design.\nRear-yard 15 ft circle + 3 ft 8 1/2 in Oakley line\nrequire survey siting and zoning confirmation.',(-7.3,0,4.40),0.145),
'R35 | Option B heading':('OPTION B - TWO CAR DETACHED',(-7.3,0,2.95),0.25),
'R35 | Option B dimensions':('20 ft x 22 ft = 440 SF\nDetached rear-yard strategy location',(-7.3,0,2.50),0.16),
'R35 | Option B coordination':('8 in CMU concept: wall thickness only.\nNo bond beam, grout, bars, footing or lintel design.\nNov 24 strategy says 15 ft circle NOT maintained;\nadministrative adjustment is identified.',(-7.3,0,1.80),0.145),
'R35 | Preliminary structural basis heading':('PRELIMINARY STRUCTURAL INPUT - NOT SEALED',(0.4,0,5.55),0.22),
'R35 | Structural basis':('S0.1 / S5.0-S5.2 (11/23/26)\n8 in CMU concept; f\'m 2,000 psi / Type S mortar / grout 2,000 psi / 9 ga joint reinforcement @ 16 in O.C. (basis only)\n3,000 psf soil bearing assumed; geotechnical report required.\n42 in frost depth; footing sizes/reinforcement by SE.\nRear lot-line wall / eccentric footing / strap assumptions unresolved.\n100 psf occupied roof-deck load assumption held; verify code.\nLintel, wall coping, roof framing and stair anchorage by SE.',(0.4,0,4.95),0.125),
'R35 | Garage fire heading':('FIRE / LOT-LINE COORDINATION HOLDS',(0.4,0,2.80),0.22),
'R35 | Garage fire basis':('No tested/listed 1-hour CMU wall assembly or penetration schedule\nwas established by the available preliminary set.\nConfirm lot-line separation, wall rating/continuity, opening protection,\nroof edge/coping, penetrations, door rating and footing projection.\nDo not infer that 8 in CMU alone establishes a rated assembly.',(0.4,0,2.20),0.125),
'R35 | Door headroom heading':('OVERHEAD DOOR / TRACK / OPENER CONFLICT',(0.4,0,0.55),0.22),
'R35 | Door headroom source':('Prior preliminary summary: ceiling approx. +7 ft 1 1/2 in;\n7 ft door head leaves only 1 1/2 in above. Insufficient for\na conventional track/opener. Raise deck approx. 1 ft OR use\n6 ft 6 in door + low-headroom track: neither approved.\nVerify applicability to selected option and supplier cut sheet.',(0.4,0,-0.05),0.125),
'R35 | Site / approval holds':('SITE / APPROVAL HOLDS',(0.4,0,-2.15),0.22),
'R35 | Site basis':('No signed survey/spot grades; no confirmed Oakley curb cut/CDOT permit;\nno exact side/rear setbacks; no verified 15 ft circle; no option selected.\nDriveway access remains conceptual. No garage enters Phase 1 area/FAR\nor the Phase 1 permit scene.',(0.4,0,-2.75),0.125),
'R35 | 1.5in headroom label':('1 1/2 in ONLY\n(track/opener conflict)',(6.1,0,0.50),0.13)
}
for name,(body,loc,size) in data.items():
 o=bpy.data.objects.get(name)
 if o:
  o.data.body=body; o.location=loc; o.data.size=size
cam=scene.camera; cam.location=(0,-18,2.2); cam.rotation_euler=(Vector((0,0,2.2))-Vector(cam.location)).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=17
out=os.path.join(os.path.dirname(blend),'renders','R35_Phase2_Garage_Structural_Fire_Coordination.png'); scene.render.filepath=out
bpy.context.window.scene=scene; bpy.ops.wm.save_as_mainfile(filepath=blend); bpy.ops.render.render(write_still=True); bpy.ops.wm.save_as_mainfile(filepath=blend)
h=hashlib.sha256(open(out,'rb').read()).hexdigest(); print('GARAGE_RENDER',out,os.path.getsize(out),h)
