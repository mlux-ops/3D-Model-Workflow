"""Phase21 original contemporary accessory mesh kit. Output metre-scale GLBs; no Unreal editor modifications."""
from __future__ import annotations
from pathlib import Path
import math, json, hashlib, datetime
import numpy as np
import trimesh

ROOT=Path(__file__).resolve().parent
OUT=ROOT/"generated_glb_r01"
OUT.mkdir(parents=True,exist_ok=True)
COL={
    "ivory":(236,229,214,255),
    "warm_white":(244,239,226,255),
    "sand":(198,178,152,255),
    "taupe":(140,120,104,255),
    "walnut":(110,77,53,255),
    "oak":(181,145,104,255),
    "rust":(168,91,68,255),
    "olive":(104,115,78,255),
    "charcoal":(46,43,40,255),
    "brass":(165,137,88,255),
    "ceramic":(215,205,188,255),
    "linen":(219,207,188,255),
}
MAT={}
for name,rgba in COL.items():
    MAT[name]=trimesh.visual.material.PBRMaterial(name="P21_"+name,baseColorFactor=list(rgba),roughnessFactor=.75 if name not in ("brass","charcoal") else .42,metallicFactor=.72 if name=="brass" else .05)

def make():
    return trimesh.Scene()
def put(sc,mesh,material,name):
    mesh.visual=trimesh.visual.TextureVisuals(material=MAT[material])
    sc.add_geometry(mesh,node_name=name,geom_name=name)
def box(sc,name,dims,pos,mat):
    m=trimesh.creation.box(extents=dims)
    m.apply_translation(pos);put(sc,m,mat,name)
def ball(sc,name,radii,pos,mat,subdivisions=2):
    m=trimesh.creation.icosphere(subdivisions=subdivisions,radius=1)
    m.apply_scale(radii);m.apply_translation(pos);put(sc,m,mat,name)
def cyl(sc,name,radius,height,pos,mat,sections=24):
    m=trimesh.creation.cylinder(radius=radius,height=height,sections=sections)
    m.apply_translation(pos);put(sc,m,mat,name)
def tapered(sc,name,bottom_r,top_r,height,pos,mat,n=32):
    v=[];faces=[]
    for z,rad in [(0,bottom_r),(height,top_r)]:
        for i in range(n):
            theta=2*math.pi*i/n;v.append([rad*math.cos(theta),rad*math.sin(theta),z-height/2])
    for i in range(n):
        j=(i+1)%n;faces.extend([[i,j,n+i],[j,n+j,n+i]])
    faces.extend([[0,(i+1)%n,i] for i in range(1,n-1)])
    faces.extend([[n,n+i,n+i+1] for i in range(1,n-1)])
    m=trimesh.Trimesh(vertices=v,faces=faces,process=False)
    m.apply_translation(pos);put(sc,m,mat,name)

def vase():
 sc=make(); tapered(sc,"stone_vase_body",.105,.045,.29,(0,0,.155),"ceramic")
 cyl(sc,"stone_vase_lip",.053,.025,(0,0,.300),"sand")
 for i in range(5):
  ang=2*math.pi*i/5
  a=.085*math.cos(ang);b=.085*math.sin(ang)
  cyl(sc,f"branch_{i}",.005,.35,(a,b,.465),"walnut",8)
  ball(sc,f"leaf_{i}",(.115,.032,.02),(a*2.2,b*2.2,.56+(i%3)*.035),"olive")
 return sc

def coffee_tray():
 sc=make();box(sc,"stone_tray_base",(.43,.28,.025),(0,0,.015),"sand")
 for i,(x,y) in enumerate([(-.12,0),(.03,-.06),(.12,.06)]):
  cyl(sc,f"vessel_{i}",.033+.015*i,.06+.03*i,(x,y,.07+.015*i),"ceramic",32)
 return sc

def books():
 sc=make()
 for i in range(7):
  box(sc,f"book_{i}",(.18,.245,.021),(0,0,.011+i*.022),["ivory","linen","rust","taupe","olive","oak","sand"][i])
 return sc

def plant():
 sc=make()
 tapered(sc,"planter",.21,.19,.36,(0,0,.19),"ceramic")
 cyl(sc,"soil",.175,.018,(0,0,.374),"taupe")
 cyl(sc,"stem",.022,1.12,(0,0,.93),"walnut")
 for i in range(13):
  a=2*math.pi*i/7.0
  r=.16+.12*((i%4)/3)
  z=.62+i*.068
  ball(sc,f"foliage_{i}",(.12+.03*(i%2),.055,.02),(math.cos(a)*r,math.sin(a)*r,z),"olive")
 return sc

def framed_art():
 sc=make()
 box(sc,"frame",(.92,.035,1.21),(0,0,.605),"walnut")
 box(sc,"canvas",(.85,.012,1.14),(0,-.027,.605),"ivory")
 box(sc,"earth_stroke_A",(.41,.006,.15),(-.15,-.037,.55),"rust")
 box(sc,"earth_stroke_B",(.23,.006,.38),(.16,-.039,.66),"sand")
 ball(sc,"earth_disc",(.135,.004,.135),(-.08,-.041,.82),"olive")
 return sc

def rug():
 sc=make()
 box(sc,"low_woven_surface",(2.4,1.65,.018),(0,0,.009),"linen")
 for k in range(10):
  x=-1.1+k*.245
  box(sc,f"subtle_weave_{k}",(.013,1.54,.001),(x,0,.0195),"sand")
 return sc

def pillow():
 sc=make();ball(sc,"soft_pillow",(.29,.095,.27),(0,0,.275),"rust",3)
 return sc

def lamp():
 sc=make();cyl(sc,"base",.11,.025,(0,0,.016),"brass")
 cyl(sc,"stem",.013,.47,(0,0,.265),"brass")
 tapered(sc,"shade",.15,.08,.21,(0,0,.58),"linen")
 return sc

def console():
 sc=make()
 box(sc,"top",(1.15,.32,.035),(0,0,.77),"oak")
 box(sc,"lower_shelf",(1.13,.30,.032),(0,0,.20),"walnut")
 for x in (-.52,.52):
  for y in (-.115,.115):
   box(sc,f"leg_{x}_{y}",(.025,.025,.76),(x,y,.38),"charcoal")
 return sc

def ottoman():
 sc=make()
 ball(sc,"rounded_seat",(.36,.31,.15),(0,0,.30),"ivory")
 cyl(sc,"lower_base",.29,.20,(0,0,.10),"oak")
 return sc

def laundry_basket():
 sc=make();tapered(sc,"basket_body",.19,.225,.39,(0,0,.205),"sand")
 cyl(sc,"linen_top",.198,.04,(0,0,.411),"linen")
 return sc

def bath_towels():
 sc=make()
 box(sc,"shelf_stone",(.43,.27,.02),(0,0,.015),"sand")
 for i in range(4):
  box(sc,f"folded_towel_{i}",(.34,.20,.04),(0,0,.049+i*.039),"warm_white" if i%2 else "linen")
 return sc

def bedroom_throw():
 sc=make()
 box(sc,"layered_textile",(1.13,.53,.025),(0,0,.02),"taupe")
 for i in range(8):
  box(sc,f"narrow_fringes_{i}",(.012,.055,.005),(-.48+i*.138,.28,.019),"linen")
 return sc

def dining_centerpiece():
 sc=make();cyl(sc,"bowl",.165,.048,(0,0,.038),"ceramic")
 for i in range(4):
  a=2*math.pi*i/4
  ball(sc,f"fruit_{i}",(.05,.05,.055),(.08*math.cos(a),.08*math.sin(a),.09),"olive" if i%2 else "rust")
 return sc

def kitchen_board():
 sc=make()
 box(sc,"cutting_board",(.32,.028,.47),(0,0,.25),"oak")
 cyl(sc,"handle_ring",.026,.031,(0,0,.48),"walnut")
 return sc

def outdoor_planter():
 sc=make();tapered(sc,"tall_planter",.29,.255,.58,(0,0,.30),"ceramic")
 cyl(sc,"soil",.235,.015,(0,0,.596),"taupe")
 for i in range(10):
  a=2*math.pi*i/10.0
  ball(sc,f"grasses_{i}",(.07,.025,.45),(.12*math.cos(a),.12*math.sin(a),.88),"olive")
 return sc

MAKERS={"P21_CeramicBranchVase":vase,"P21_StoneCoffeeTray":coffee_tray,
"P21_StackedBooks":books,"P21_IndoorPlantInPot":plant,
"P21_ContemporaryFramedArt":framed_art,"P21_TonalWovenRug_240x165":rug,
"P21_RustAccentPillow":pillow,"P21_BrassTableLamp":lamp,
"P21_SlimOakConsole":console,"P21_LowIvoryOttoman":ottoman,
"P21_LaundryBasket":laundry_basket,"P21_FoldedBathTowels":bath_towels,
"P21_BedroomThrow":bedroom_throw,"P21_DiningCenterpiece":dining_centerpiece,
"P21_KitchenBoard":kitchen_board,"P21_OutdoorPlanter":outdoor_planter}
records=[]
for name,fn in MAKERS.items():
 sc=fn()
 path=OUT/(name+".glb")
 if path.exists():raise RuntimeError("No overwrite:"+str(path))
 sc.export(file_obj=str(path),file_type="glb")
 bound=sc.bounds
 size=(bound[1]-bound[0]).tolist()
 records.append({"name":name,"source":"Original SHB Phase21 procedural kit","format":"GLB","units":"metres","path":path.as_posix(),"bounds_m":[round(float(x),4) for x in size],"bytes":path.stat().st_size,"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),"mesh_components":len(sc.geometry),"installed_in_unreal":False})
receipt=ROOT/"R01_ORIGINAL_CONTEMPORARY_DECOR_KIT_MANIFEST.json"
if receipt.exists():raise RuntimeError("Manifest exists")
receipt.write_text(json.dumps({"schema":"P21.original_decor_kit.v1","date_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"coordinate_system":"Right-handed Z-up, metres; Unreal imports must use cm conversion factor 100 and preserve original scales","materials":"Original PBR materials; warm contemporary palette","source_authority":"New Phase21 accessory models; not existing furniture fixtures or manufacturer products","files":records},indent=2)+"\n",encoding="utf-8")
print("GENERATED",len(records),"GLB files",sum(x["bytes"] for x in records),"bytes")
for v in records:print(v["name"],v["bounds_m"],v["mesh_components"],v["bytes"])
