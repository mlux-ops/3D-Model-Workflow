import bpy, json, math
from pathlib import Path
from mathutils import Vector

ROOT = Path(bpy.data.filepath).resolve().parent.parent
OUT = ROOT / "delivery_R19"
OUT.mkdir(exist_ok=True)
blend = OUT / "Cullom_Phase1_R19_Architectural_Coordination.blend"
scene = bpy.data.scenes.get("01 | Phase1 Nov25 - R18 extended adjacent context")
if scene is None: raise RuntimeError("R18 Phase 1 scene missing")
if bpy.context.window: bpy.context.window.scene = scene
IN = 1.0 / 39.37007874015748

def coll(name, parent=None):
    c=bpy.data.collections.get(name)
    if c is None: c=bpy.data.collections.new(name)
    p=parent or scene.collection
    if c.name not in [x.name for x in p.children]: p.children.link(c)
    return c

def mat(name, rgba, rough=0.7, metal=0.0, alpha=1.0):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color=rgba
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    if bs:
        bs.inputs["Base Color"].default_value=rgba
        bs.inputs["Roughness"].default_value=rough
        bs.inputs["Metallic"].default_value=metal
        if "Alpha" in bs.inputs: bs.inputs["Alpha"].default_value=alpha
    if alpha<1:
        try: m.surface_render_method='BLENDED'
        except: pass
    return m

def box(name, center, dims, angle, material, c, props):
    w,t,h=[v*IN for v in dims]
    vs=[(-w/2,-t/2,-h/2),(w/2,-t/2,-h/2),(w/2,t/2,-h/2),(-w/2,t/2,-h/2),(-w/2,-t/2,h/2),(w/2,-t/2,h/2),(w/2,t/2,h/2),(-w/2,t/2,h/2)]
    fs=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]
    me=bpy.data.meshes.new(name+" mesh"); me.from_pydata(vs,[],fs); me.materials.append(material); me.update()
    o=bpy.data.objects.new(name,me); o.location=tuple(v*IN for v in center); o.rotation_euler.z=math.radians(angle); c.objects.link(o)
    for k,v in props.items(): o[k]=v
    return o

def leaf(name, hinge, end, width, height, z, thickness, material, c, props):
    dx=end[0]-hinge[0]; dy=end[1]-hinge[1]; ln=math.hypot(dx,dy)
    ux,uy=dx/ln,dy/ln; angle=math.degrees(math.atan2(dy,dx))
    return box(name,(hinge[0]+ux*width/2,hinge[1]+uy*width/2,z+height/2),(width,thickness,height),angle,material,c,props)

def axis_leaf(name, center, axis, width, height, z, thickness, material, c, props, offset=0):
    if axis=='X': a=0; x,y=center[0],center[1]+offset
    else: a=90; x,y=center[0]-offset,center[1]
    return box(name,(x,y,z+height/2),(width,thickness,height),a,material,c,props)

doorroot=coll("R19 | Door assemblies")
levels={x:coll("R19 | Doors | "+x,doorroot) for x in ("LL","1F","2F")}
holds=coll("R19 | Coordination holds")
roofroot=coll("R19 | Roof cover + pavers")
roofcover=coll("R19 | Main roof cover - design intent",roofroot)
pavers=coll("R19 | Roof paver pattern - diagrammatic",roofroot)
dm=mat("R19 | Door neutral",(0.72,0.72,0.68,1)); fm=mat("R19 | Door frame neutral",(0.35,0.36,0.35,1),0.6,0.15)
gm=mat("R19 | Sauna glass diagrammatic",(0.55,0.72,0.78,0.35),0.12,0,0.35); pm=mat("R19 | Roof paver neutral",(0.52,0.53,0.51,1),0.86)
cm=mat("R19 | Roof cover neutral finish TBD",(0.31,0.33,0.34,1),0.58,0.35)

doors=[]
def sw(tag,lv,h,e,w,kind="paint_grade_swing",height=96,note=""):
    doors.append(dict(tag=tag,level=lv,kind=kind,hinge=h,end=e,width=w,height=height,note=note))
def pk(tag,lv,c,axis,w,note=""):
    doors.append(dict(tag=tag,level=lv,kind="pocket",center=c,axis=axis,width=w,height=84,note=note))
def sl(tag,lv,c,axis,w,note=""):
    doors.append(dict(tag=tag,level=lv,kind="sliding_closet",center=c,axis=axis,width=w,height=96,note=note))

# LL, 1F, 2F current-plan door tags. Dimensions are DXF leaf/opening evidence; heights are visual placeholders.
sl("B01","LL",(229.50,211.80),"X",52.40,"Bypass closet; panel overlap and track diagrammatic")
sl("B02","LL",(292.85,186.10),"X",52.50,"Bypass closet; panel overlap and track diagrammatic")
sw("B03","LL",(324.09,180.19),(305.97,159.54),26.27)
sw("B04","LL",(324.09,218.02),(297.85,218.02),26.27)
sw("B05","LL",(416.43,250.61),(416.43,221.80),30.07)
doors.append(dict(tag="B06",level="LL",kind="hold",marker=(549.56,163.11),note="Current plan does not resolve leaf/swing geometry"))
sw("B07","LL",(571.87,293.55),(571.87,263.51),26.27,"louvered_swing",note="Mechanical louvered door; nominal 30in note")
sw("B08","LL",(585.00,220.48),(585.00,249.23),26.27,note="Gym-hall swing; nominal 30in note")
sw("B09","LL",(651.22,261.10),(627.40,261.10),24.07,"glass_swing",note="Sauna glass door; nominal 24in note")
pk("B10","LL",(591.55,251.72),"Y",28.56,"Bath 3 pocket; nominal 30in note")
pk("B11","LL",(624.93,231.96),"X",25.59,"WC pocket; nominal 28in note")
sw("102","1F",(417.11,53.03),(417.11,14.68),38.35,"entry_swing",note="Entry leaf from plan; finish not selected")
pk("103","1F",(611.83,299.20),"Y",28.0,"Powder pocket; 28in x 7ft earlier ID intent only")
sw("106","1F",(205.03,199.98),(205.03,238.08),34.96)
doors.append(dict(tag="G01",level="1F",kind="hold",marker=(742,185),note="Rear passage shown open; owner confirmation required"))
sw("201","2F",(293.05,289.55),(293.05,261.52),28.03)
pk("202","2F",(293.20,236.86),"Y",26.37,"Pocket opening 26.37in; older ID nominal 28in")
doors.append(dict(tag="203",level="2F",kind="double_swing",leafs=[((332.82,256.05),(351.36,277.27),26.22),((385.26,256.05),(366.72,277.27),26.22)],height=96,note="Double leaf from two plan arcs; clear opening unverified"))
sw("204","2F",(404.16,218.92),(377.92,218.92),26.27)
sw("205","2F",(442.43,198.88),(442.43,170.27),28.64)
sw("206","2F",(450.93,107.95),(478.96,107.95),26.73)
sw("207","2F",(450.93,153.67),(480.97,153.67),28.64)
pk("208","2F",(531.81,114.85),"X",28.0)
sw("209","2F",(571.69,107.95),(547.19,107.95),24.53)
sw("210","2F",(571.69,151.77),(545.40,151.77),26.27)
sw("211","2F",(605.01,198.88),(578.80,198.88),26.27)
sw("212","2F",(604.14,256.05),(604.14,284.08),28.03,note="Leaf line 28.03in; swing radius differs, verify")
sw("213","2F",(612.41,207.01),(612.41,180.31),26.70)

for d in doors:
    lv=d["level"]; c=levels[lv]; tag=d["tag"]; kind=d["kind"]; z={"LL":-62,"1F":64,"2F":190}[lv]
    if kind=="hold":
        o=bpy.data.objects.new("R19 | "+lv+" "+tag+" | HOLD",None); o.empty_display_type='CUBE'; o.location=(d["marker"][0]*IN,d["marker"][1]*IN,(z+48)*IN); holds.objects.link(o)
        o["door_mark"]=tag; o["coordination_status"]="HOLD"; o["note"]=d["note"]; o.hide_render=True
        continue
    props={"door_mark":tag,"door_type":kind,"source":"P1_"+lv+".dxf","visual_only":True,"not_for_construction":True,"fit_verified":False,"note":d.get("note","")}
    if kind in ("sliding_closet","pocket"):
        w=d["width"]; h=d["height"]; center=d["center"]; axis=d["axis"]
        if kind=="sliding_closet":
            for i,off in enumerate((-w/4,w/4)):
                cc=(center[0]+(off if axis=="X" else 0),center[1]+(off if axis=="Y" else 0))
                axis_leaf(f"R19 | {lv} {tag} | leaf {i+1}",cc,axis,w*0.52,h,z,1.25,dm,c,{**props,"leaf_index":i+1},0.6 if i==0 else -0.6)
        else:
            axis_leaf(f"R19 | {lv} {tag} | pocket leaf",center,axis,w,h,z,1.75,dm,c,{**props,"pocket_direction":"not resolved","shown_at_opening_for_visualization":True})
    elif kind=="double_swing":
        for i,(hng,end,w) in enumerate(d["leafs"]): leaf(f"R19 | {lv} {tag} | leaf {i+1}",hng,end,w,d["height"],z,1.75,dm,c,{**props,"leaf_index":i+1})
    else:
        hng,end,w=d["hinge"],d["end"],d["width"]
        if kind=="glass_swing":
            dx=end[0]-hng[0]; dy=end[1]-hng[1]; ln=math.hypot(dx,dy); ux,uy=dx/ln,dy/ln; a=math.degrees(math.atan2(dy,dx)); cx=hng[0]+ux*w/2; cy=hng[1]+uy*w/2; cz=z+d["height"]/2
            box(f"R19 | {lv} {tag} | glass",(cx,cy,cz),(w-2.5,0.35,d["height"]-2.5),a,gm,c,props)
            box(f"R19 | {lv} {tag} | top rail",(cx,cy,cz+d["height"]/2-0.6),(w,1.0,1.2),a,fm,c,props)
            box(f"R19 | {lv} {tag} | bottom rail",(cx,cy,cz-d["height"]/2+0.6),(w,1.0,1.2),a,fm,c,props)
        elif kind=="louvered_swing":
            base=leaf(f"R19 | {lv} {tag} | louver frame",hng,end,w,d["height"],z,1.75,fm,c,props)
            dx=end[0]-hng[0]; dy=end[1]-hng[1]; ln=math.hypot(dx,dy); a=math.degrees(math.atan2(dy,dx)); ux,uy=dx/ln,dy/ln; cx=hng[0]+ux*w/2; cy=hng[1]+uy*w/2; cz=z+d["height"]/2
            for i in range(22): box(f"R19 | {lv} {tag} | louver {i+1:02d}",(cx,cy,cz-42+i*4),(w-3,0.55,0.75),a,dm,c,props)
        else: leaf(f"R19 | {lv} {tag} | leaf",hng,end,w,d["height"],z,1.75,dm,c,props)

# Window owner-direction opening widths. Wall cutouts are attempted only after retaining an immutable source mesh.
window_targets={"W104":64.375,"W108":103.5,"W113":49.5}
wall=bpy.data.objects.get("P1_1F | wall assemblies - CAD profile")
window_results=[]
if wall:
    backupc=coll("R19 | Preserved source geometry")
    backup=wall.copy(); backup.data=wall.data.copy(); backup.name="R18 | P1_1F wall assemblies - preserved"; backupc.objects.link(backup); backup.hide_render=True; backup.hide_viewport=True; backup.hide_set(True)
    wall.data=wall.data.copy()
    try:
        for mark,target in window_targets.items():
            # The R18 wall mesh has explicit CAD opening cuts. Expand each cut only along its wall axis.
            headwall=bpy.data.objects.get(mark+" | head wall"); sillwall=bpy.data.objects.get(mark+" | sill wall")
            head=bpy.data.objects.get(mark+" | head"); sill=bpy.data.objects.get(mark+" | sill"); igu=bpy.data.objects.get(mark+" | IGU")
            jambs=[bpy.data.objects.get(mark+" | jamb L"),bpy.data.objects.get(mark+" | jamb R")]
            if not all([headwall,sillwall,head,sill,igu,*jambs]):
                window_results.append({"mark":mark,"status":"HOLD","reason":"Named component missing"}); continue
            # W104 lies on X-normal wall: width along Y. W108/W113 lie on Y-normal wall: width along X.
            axis=1 if mark=="W104" else 0
            def bounds(o):
                ps=[o.matrix_world @ Vector(v) for v in o.bound_box]
                return [min(p[axis] for p in ps),max(p[axis] for p in ps)]
            old=bounds(headwall); oldw=(old[1]-old[0])/IN; center=(old[0]+old[1])/2
            # Expand head/sill wall strips on the window axis; preserve centerline.
            for obj in (headwall,sillwall):
                inv=obj.matrix_world.inverted()
                for v in obj.data.vertices:
                    wp=obj.matrix_world @ v.co; wp[axis]=center+(wp[axis]-center)*(target/oldw); v.co=inv @ wp
                obj.data.update()
            # Glass/frame target is kept smaller than the rough opening by the current jamb clearance ratio.
            head_old=bounds(head); frame_old=(head_old[1]-head_old[0])/IN
            target_frame=target-(oldw-frame_old)
            for obj in (head,sill,igu):
                inv=obj.matrix_world.inverted()
                for v in obj.data.vertices:
                    wp=obj.matrix_world @ v.co; wp[axis]=center+(wp[axis]-center)*(target_frame/frame_old); v.co=inv @ wp
                obj.data.update()
            delta=(target-oldw)*IN/2
            for jamb in jambs:
                jb=bounds(jamb); direction=-1 if (jb[0]+jb[1])/2<center else 1
                mw=jamb.matrix_world.copy(); mw.translation[axis]+=direction*delta; jamb.matrix_world=mw
            for obj in [headwall,sillwall,head,sill,igu,*jambs]:
                obj["R19_owner_directed_opening_width_in"]=target; obj["R19_centerline_preserved"]=True; obj["R19_not_for_construction"]=True
            window_results.append({"mark":mark,"status":"APPLIED","previous_opening_in":oldw,"target_opening_in":target,"previous_frame_in":frame_old,"target_frame_in":target_frame})
    except Exception as e:
        wall.data=backup.data.copy()
        window_results.append({"status":"HOLD","reason":"Window boolean/mesh adjustment failed; original wall mesh restored","error":str(e)})
else:
    window_results.append({"status":"HOLD","reason":"1F wall assembly not found"})

# Roof pavers: A104 roof hatch paver zone is extended as a graphic pattern; no thickness or structural design implied.
def roof_z(y):
    if y<=197.5: return 327.25+(y-48.0)*(330.4375-327.25)/(197.5-48.0)
    return 330.4375-(y-197.5)*(330.4375-327.25)/(347.0-197.5)
verts=[]; faces=[]; ax,ay=276.45,154.67; sx,sy=20.97,22.86; gap=0.25
for i in range(-7,24):
    x0=ax+i*sx+gap/2; x1=ax+(i+1)*sx-gap/2
    for j in range(-6,10):
        y0=ay+j*sy+gap/2; y1=ay+(j+1)*sy-gap/2
        if x1<155.2 or x0>738.4 or y1<48 or y0>347: continue
        x0=max(155.2,x0); x1=min(738.4,x1); y0=max(48,y0); y1=min(347,y1)
        if x1-x0<4 or y1-y0<4: continue
        cx=(x0+x1)/2; cy=(y0+y1)/2
        if 416.2<cx<601.6 and 194.9<cy<348.7: continue
        k=len(verts); verts.extend([(x0*IN,y0*IN,(roof_z(y0)+0.08)*IN),(x1*IN,y0*IN,(roof_z(y0)+0.08)*IN),(x1*IN,y1*IN,(roof_z(y1)+0.08)*IN),(x0*IN,y1*IN,(roof_z(y1)+0.08)*IN)]); faces.append((k,k+1,k+2,k+3))
me=bpy.data.meshes.new("R19 | paver pattern mesh"); me.from_pydata(verts,[],faces); me.materials.append(pm); me.update(); po=bpy.data.objects.new("R19 | Roof pavers - pattern extended",me); pavers.objects.link(po)
for k,v in {"source":"A104 roof plan / H10","basis":"Pavers on adjustable pedestals; extend to open roof per H10","module_x_in":sx,"module_y_in":sy,"joint_gap_in":gap,"module_product_selected":False,"thickness":"overlay only; not specified","visual_only":True,"not_for_construction":True}.items(): po[k]=v

# Main roof cover interpretation: envelope only; structural posts/supports deliberately shown as location markers.
x0,x1=263.4,416.2; y0,y1=194.9,340.4; top=447.25; floor=330.4375
box("R19 | Main roof cover envelope - design intent",((x0+x1)/2,(y0+y1)/2,top-1),(x1-x0,y1-y0,2),0,cm,roofcover,{"source":"Owner 11/22 direction in A104","status":"DESIGN INTENT INTERPRETATION","open_sides":"South and East","structure":"HOLD - S-103 / SE","slope_drainage":"HOLD","footprint":"Approximate paver zone; exact cover dimensions not provided","visual_only":True,"not_for_construction":True})
box("R19 | Main roof cover solid screen wall",((x0+x1)/2,y0,(top+floor)/2),(x1-x0,1,top-floor),0,fm,roofcover,{"source":"A104 owner note: full-height solid screen wall on one side","thickness":"diagrammatic","structural_design":"HOLD","visual_only":True,"not_for_construction":True})
for i,(px,py,pz) in enumerate([(x0,y0,floor),(x0,y1,roof_z(y1)),(x1,y1,roof_z(y1))],1):
    box(f"R19 | Roof cover post location {i}",(px,py,(top+pz)/2),(1.5,1.5,top-pz),0,fm,roofcover,{"source":"A104: 3 posts to S-103","post_size":"NOT SPECIFIED; marker only","structural_design":"HOLD - SE / S-103","visual_only":True,"not_for_construction":True})

for name,loc,note in [("H3 bifold threshold",(508,194.9,327.25),"Floor +27ft3.25in vs outside paver +27ft6.3125in; 3.0625in difference. Threshold, receptor, waterproofing and door geometry held."),("H9 mechanical louvered door",(574,341,327.25),"North wall location shown; exact opening and assembly not dimensioned."),("Roof E scupper and gutter",(738,197.5,327.25),"Scupper/gutter/downspout splash-pad interface held; no detail geometry inferred.")]:
    o=bpy.data.objects.new("R19 | "+name+" | HOLD",None); o.empty_display_type='CUBE'; o.location=tuple(v*IN for v in loc); o.hide_render=True; holds.objects.link(o); o["coordination_status"]="HOLD"; o["note"]=note; o["not_for_construction"]=True

# Window coordination requirements.
for o in bpy.data.objects:
    mark=str(o.get("window_mark",""))
    if mark in ("W203","W207"):
        o["R19_guard_required"]=True; o["R19_WOCD_required"]=True; o["R19_tempered_glazing_required"]=True; o["R19_engineering_hold"]=True
    if mark=="W206": o["R19_operable_type"]="tilt-only"; o["R19_keepout_required"]=True

try: bpy.ops.file.pack_all()
except: pass
receipt={"revision":"BL-R19","baseline":"BL-R18","scene":scene.name,"new_object_count":sum(o.name.startswith("R19 |") for o in bpy.data.objects),"door_records":len(doors),"door_leaf_and_marker_objects":sum(o.name.startswith("R19 |") and "door_mark" in o for o in bpy.data.objects),"window_revisions":window_results,"paver_faces":len(faces),"roof_cover_approx_area_sf":(x1-x0)*(y1-y0)/144,"roof_cover_status":"Owner-directed design-intent envelope; structure, footprint, slope, drainage and connections held.","preservation":"Existing R18 scene objects, neighborhood, cameras, materials, textures and registration retained; source R18 file not overwritten.","not_for_construction":True}
(OUT/"R19_BUILD_RECEIPT.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
(OUT/"R19_DOOR_MANIFEST.json").write_text(json.dumps({"basis":"November 25 DXF plan linework; heights are visual placeholders where not dimensioned.","doors":doors,"not_for_construction":True},indent=2),encoding="utf-8")
(OUT/"R19_WINDOW_REVISIONS.json").write_text(json.dumps(window_results,indent=2),encoding="utf-8")
bpy.ops.wm.save_as_mainfile(filepath=str(blend))
print(json.dumps({"saved":str(blend),"doors":len(doors),"window_results":window_results,"paver_faces":len(faces),"receipt":receipt},indent=2))
