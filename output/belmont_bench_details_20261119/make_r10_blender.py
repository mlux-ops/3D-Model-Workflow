import bpy,bmesh,math,os
from pathlib import Path
from mathutils import Vector
from math import radians
p=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene
s.name='Belmont PH | R10 width study';s.unit_settings.system='IMPERIAL';s.unit_settings.scale_length=.0254;s.unit_settings.length_unit='INCHES'
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=10;s.cycles.max_bounces=4
s.render.resolution_x=1260;s.render.resolution_y=620;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX'
s.world=bpy.data.worlds.new('Soft daylight');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.84,.89,1,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.48
def mat(n,c,rough=.6):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=rough;return m
tile=mat('Terrazzo | illustrative warm aggregate',(.69,.65,.57),.49)
nt=tile.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');obj=nt.nodes.new('ShaderNodeObjectInfo')
scale=nt.nodes.new('ShaderNodeVectorMath');scale.operation='SCALE';nt.links.new(tc.outputs['Object'],scale.inputs[0]);scale.inputs['Scale'].default_value=1/24
rnd=nt.nodes.new('ShaderNodeVectorMath');rnd.operation='SCALE';rnd.inputs[0].default_value=(2.75,1.3,3.45);nt.links.new(obj.outputs['Random'],rnd.inputs['Scale'])
vec=nt.nodes.new('ShaderNodeVectorMath');vec.operation='ADD';nt.links.new(scale.outputs[0],vec.inputs[0]);nt.links.new(rnd.outputs[0],vec.inputs[1])
img=nt.nodes.new('ShaderNodeTexImage');img.image=bpy.data.images.load(str(p/'R10_illustrative_terrazzo.png'));img.image.pack();img.projection='BOX';img.projection_blend=.02;nt.links.new(vec.outputs[0],img.inputs[0]);nt.links.new(img.outputs['Color'],nt.nodes.get('Principled BSDF').inputs['Base Color'])
joint=mat('Grout / motion joint visualization',(.135,.125,.105),.83);wall=mat('Neutral backdrop | wall datum',(.34,.375,.38),.87);floor=mat('Neutral backdrop | floor datum',(.54,.53,.50),.75)
def fine(m,sc,amount):
 nt=m.node_tree;n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=sc;n.inputs['Detail'].default_value=2;b=nt.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=amount;b.inputs['Distance'].default_value=.045;nt.links.new(n.outputs['Fac'],b.inputs['Height']);nt.links.new(b.outputs['Normal'],nt.nodes.get('Principled BSDF').inputs['Normal'])
fine(wall,240,.19);fine(floor,135,.13)
def ring(name,low,high,m,col,bev=.0):
 vs=low+high;n=len(low);fs=[list(range(n-1,-1,-1)),list(range(n,2*n))]+[[i,(i+1)%n,(i+1)%n+n,i+n] for i in range(n)]
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],fs);mesh.update();bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
 o=bpy.data.objects.new(name,mesh);col.objects.link(o);o.data.materials.append(m)
 if bev: mod=o.modifiers.new('Small relieved arris | conceptual','BEVEL');mod.width=bev;mod.segments=2
 return o
def box(n,x0,x1,y0,y1,z0,z1,ma,col):return ring(n,[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0)],[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],ma,col)
def area(n,loc,energy,size,target,colr,coll):
 da=bpy.data.lights.new(n,'AREA');da.energy=energy;da.shape='DISK';da.size=size;da.color=colr;o=bpy.data.objects.new(n,da);coll.objects.link(o);o.location=loc;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def make(ox,w,centers,tag):
 c=bpy.data.collections.new(tag);s.collection.children.link(c)
 j=.125;t=18/25.4;D=17;H=lambda y:18+y/48;ext=.75;P=7.5;ip=.035
 xl=ox-w/2;xr=ox+w/2;routes=[xl]+[xl+v for v in centers]+[xr];segs=[(routes[i]+(j/2 if i>0 else 0),routes[i+1]-(j/2 if i<len(routes)-2 else 0)) for i in range(len(routes)-1)]
 box('Ground / local shower finish datum',ox-65,ox+65,-55,61,-.7,-.055,floor,c)
 box('Wall / finished face 1.5 in clear of rear',ox-65,ox+65,18.5,20.5,-.6,65,wall,c)
 # continuous gray backing at field joints; tapered top backing leaves recess for stone faces
 box('Substrate behind upper joints',xl+.035,xr-.035,.035,D-.035,P+.035,18-t-.045,joint,c)
 ring('Support below cap field joints',[(xl+.1,.1,18-t-.2),(xr-.1,.1,18-t-.2),(xr-.1,D-.1,18-t-.2),(xl+.1,D-.1,18-t-.2)],[(xl+.1,.1,H(.1)-.06),(xr-.1,.1,H(.1)-.06),(xr-.1,D-.1,H(D-.1)-.06),(xl+.1,D-.1,H(D-.1)-.06)],joint,c)
 box('Plinth backing behind field joints',xl+ext+.04,xr-ext-.04,ext+.04,D-ext-.04,.02,P-.025,joint,c)
 def cap(a,b,i):
  il=t if i==0 else 0;ir=t if i==len(segs)-1 else 0
  q=[(a,0),(b,0),(b,D),(a,D)];qb=[(a+il,t),(b-ir,t),(b-ir,D-t),(a+il,D-t)]
  return ring('C%d | cap %.4f in long points'%(i+1,b-a),[(x,y,H(y)-t) for x,y in qb],[(x,y,H(y)) for x,y in q],tile,c,.012)
 for i,(a,b) in enumerate(segs):cap(a,b,i)
 for rear in [False,True]:
  yy=D if rear else 0;sg=-1 if rear else 1;typ='Rear' if rear else 'Front'
  for i,(a,b) in enumerate(segs):
   bi=a+(t if i==0 else 0);bj=b-(t if i==len(segs)-1 else 0)
   ring(f'{typ} fascia {i+1}',[(a,yy,P),(b,yy,P),(b,yy,H(yy)),(a,yy,H(yy))],[(bi,yy+sg*t,P+t),(bj,yy+sg*t,P+t),(bj,yy+sg*t,H(yy+sg*t)-t),(bi,yy+sg*t,H(yy+sg*t)-t)],tile,c,.012)
   # perimeter return section: outside miter & inside square butt above recessed plinth
   stop=ext+t; ln=a+(stop if i==0 else 0);rn=b-(stop if i==len(segs)-1 else 0)
   ring(f'{typ} return {i+1} | square butt inside',[(a,yy,P),(b,yy,P),(rn,yy+sg*stop,P),(ln,yy+sg*stop,P)],[(bi,yy+sg*t,P+t),(bj,yy+sg*t,P+t),(rn,yy+sg*stop,P+t),(ln,yy+sg*stop,P+t)],tile,c,.007)
   a=max(a,xl+ext);b=min(b,xr-ext);bi=a+(t if i==0 else 0);bj=b-(t if i==len(segs)-1 else 0);y0=yy+sg*ext
   ring(f'{typ} plinth {i+1}',[(a,y0,.04),(b,y0,.04),(b,y0,P-ip),(a,y0,P-ip)],[(bi,y0+sg*t,.04),(bj,y0+sg*t,.04),(bj,y0+sg*t,P-ip),(bi,y0+sg*t,P-ip)],tile,c,.012)
 for left in [True,False]:
  xx=xl if left else xr;sg=1 if left else -1;typ='Left' if left else 'Right'
  ring(typ+' upper end',[(xx,0,P),(xx,D,P),(xx,D,H(D)),(xx,0,H(0))],[(xx+sg*t,t,P+t),(xx+sg*t,D-t,P+t),(xx+sg*t,D-t,H(D-t)-t),(xx+sg*t,t,H(t)-t)],tile,c,.012)
  st=ext+t
  ring(typ+' return',[(xx,0,P),(xx,D,P),(xx+sg*st,D-st,P),(xx+sg*st,st,P)],[(xx+sg*t,t,P+t),(xx+sg*t,D-t,P+t),(xx+sg*st,D-st,P+t),(xx+sg*st,st,P+t)],tile,c,.008)
  xx=xx+sg*ext;ring(typ+' plinth',[(xx,ext,.04),(xx,D-ext,.04),(xx,D-ext,P-ip),(xx,ext,P-ip)],[(xx+sg*t,ext+t,.04),(xx+sg*t,D-ext-t,.04),(xx+sg*t,D-ext-t,P-ip),(xx+sg*t,ext+t,P-ip)],tile,c,.012)
 da=bpy.data.cameras.new(tag+' camera');cam=bpy.data.objects.new(tag+' camera',da);c.objects.link(cam);da.type='ORTHO';da.ortho_scale=66;cam.location=(ox+33,-81,50);cam.rotation_euler=(Vector((ox,7.5,9))-cam.location).to_track_quat('-Z','Y').to_euler()
 area('Key daylight',(ox-32,-25,64),84000,46,(ox,5,8),(1,.91,.80),c)
 area('Soft fill',(ox+30,-30,30),22000,35,(ox,6,7),(.80,.88,1),c)
 c['finished_width_inches']=w;c['tile_stock_inches']=24;c['status']='review study only; no fabrication or capacity approval'
 return cam
ca=make(0,54,[18,36],'A | R09 | 54 in');cb=make(150,48.125,[24.0625],'B | full tile widths | 48 1-8 in')
s.camera=cb
s['project']='651 W Belmont | PH primary shower bench';s['basis']='D=17 in; front H=18 in; seat slope 1:48; rear wall clearance 1.5 in; 3/4 in inset on each side. Source geometry receipt f4d37bb1-8fcf-45d8-b520-f11dcb621bf7, original Casework38 instance 12779630; design study only.'
s['width_rule']='Finished proposed width = 2 x actual usable long-point width + approved center joint. Example 2 x 24 + 1/8 = 48 1/8 inches.'
# ensure foreground arrangement is accessible when opened
for sc in bpy.data.screens:
 for a in sc.areas:
  if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.clip_end=2000
bpy.ops.wm.save_as_mainfile(filepath=str(p/'651_Belmont_Shower_Bench_R10_Width_Study.blend'))
for cam,key in [(ca,'54'),(cb,'48')]:
 s.camera=cam;s.render.filepath=str(p/f'R10_render_{key}.png');bpy.ops.render.render(write_still=True)

