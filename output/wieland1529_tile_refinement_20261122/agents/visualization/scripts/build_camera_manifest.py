"""Reconstruct all 28 selected view settings in a factory-empty Blender process; no model loaded."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import bpy
from mathutils import Vector, Matrix

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parents[3]
PRIOR = PROJECT / "output/wieland_bathroom_continuation_20261122/native"
assert not bpy.data.filepath and "--factory-startup" in __import__("sys").argv

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def pose(position,target):
    location=Vector(position)
    direction=Vector(target)-location
    rotation=direction.to_track_quat("-Z","Y").to_euler()
    matrix=rotation.to_matrix().to_4x4()
    matrix.translation=location
    actual=-(matrix.to_3x3().col[2])
    assert (actual.normalized()-direction.normalized()).length < 0.000002
    return [[float(v) for v in row] for row in matrix]

catalog=read(ROOT/"evidence/r01/camera-parity.json")
extras={"North":{
    "Primary-freestanding-filler":[[-12.65,12.10,6.27],[-13.72,11.77,5.78],26],
    "Powder-faucet-detail":[[-9.67,9.99,3.19],[-9.396,10.59,2.97],37]},
    "South":{
    "Bath-4-faucet-detail":[[-2.08,24.15,9.83],[-1.47,24.50,9.51],38],
    "Powder-faucet-detail":[[-6.43,19.65,12.95],[-6.756,18.94,12.70],37]}}
views=[]
scene_locks={}
for unit in ("North","South"):
    native=read(ROOT/"evidence/r01"/f"{unit}-native-baseline.json")
    supplement=read(ROOT/"evidence/r01"/f"{unit}-surface-supplement.json")
    implementation=read(PRIOR/"delivery/verification"/f"{unit}-implementation-r01.json")
    c=catalog[unit]
    manual={row[0]:row[1:] for row in c["scriptViewDefinitions"]["wet"]}
    dry=dict(c["scriptViewDefinitions"]["dry"])
    framing={row[0]:row[1:] for row in c["scriptViewDefinitions"]["framing"]}
    for correction in implementation["corrections"]:
        anchor=Vector(correction["newAnchor"])
        gap=anchor-Vector(correction["support"][1]["point"])
        axis=max((0,1),key=lambda k:abs(gap[k]))
        direction=Vector((0,0,0));direction[axis]=1 if gap[axis]>0 else -1
        manual["Correction-"+correction["id"]]=[list(anchor+direction*.82+Vector((0,0,.18))),list(anchor),30]
    manual.update(extras[unit])
    scene_locks[unit]={"sourceSha256":native["summary"]["sourceSha256"],
                       "frame":native["scene"]["frame"],"units":native["scene"]["units"],
                       "view":native["scene"]["view"],"display":native["scene"]["display"],
                       "worldSha256":digest(native["scene"]["world"]),
                       "lightsSha256":digest(native["lights"]),"lights":len(native["lights"]),
                       "collectionsSha256":digest(native["collections"]),
                       "savedRenderSettings":native["scene"]["render"],"savedCyclesSettings":native["scene"]["cycles"]}
    for selected in c["selectedViews"]:
        label=selected["label"]
        receipt_tag="framing-r02" if label in framing else "final-r01"
        receipt=next(row for row in c["renderReceipts"][receipt_tag]["views"] if row["label"]==label)
        record={"unit":unit,"label":label,"title":selected["title"],"sourceGalleryPath":selected["relativePath"],
                "sourceGallerySha256":selected["sha256"],"sourceReceipt":receipt_tag,
                "openingFrame":native["scene"]["frame"]}
        if label in framing or label in manual:
            location,target,lens=(framing if label in framing else manual)[label]
            camera={"kind":"temporary_review_camera","sourceObjectName":"Continuation review camera",
                    "matrixWorld":pose(location,target),"location":location,"target":target,
                    "settings":{**supplement["newCameraRnaDefaults"],"lens":float(lens)},
                    "dof":{"use_dof":False},"lookAtAlgorithm":"Vector(target-location).to_track_quat('-Z','Y').to_euler()"}
            fill_position=list(Vector(location)+Vector((0,0,.15)))
            fill_matrix=[row[:] for row in camera["matrixWorld"]]
            for axis in range(3):fill_matrix[axis][3]=fill_position[axis]
            fill={"enabled":True,"name":"Continuation review fill","type":"AREA","energyW":10.0,
                  "shape":"DISK","sizeM":.36,"visibleGlossy":False,"matrixWorld":fill_matrix}
            record["framingOverride"]=label in framing
        else:
            assert label in dry,(unit,label,"Unknown selected view")
            name=dry[label]
            state=native["cameras"][name]
            camera={"kind":"existing_scene_camera","sourceObjectName":name,"matrixWorld":state["matrix"],
                    "location":[state["matrix"][i][3] for i in range(3)],"settings":state["settings"],"dof":state["dof"]}
            fill={"enabled":False}
            record["framingOverride"]=False
        error=max(abs(camera["location"][axis]-receipt["cameraPosition"][axis]) for axis in range(3))
        lens_error=abs(camera["settings"]["lens"]-receipt["lens"])
        assert error < .00001 and lens_error < .00001,(unit,label,error,lens_error)
        record.update({"camera":camera,"reviewFill":fill,"positionReceiptResidualM":error,"lensReceiptResidualMm":lens_error})
        record["cameraAndFillSha256"]=digest({"camera":camera,"reviewFill":fill})
        views.append(record)
assert len(views)==28 and sum(v["framingOverride"] for v in views)==6
settings={"engine":"CYCLES","device":"GPU","computeDeviceType":"OPTIX","deviceNameContains":"4080",
          "samples":32,"adaptiveMinSamples":4,"adaptiveThreshold":.10,"useDenoising":True,"denoiser":"OPTIX",
          "timeLimitSeconds":12,"persistentData":True,"resolution":[800,600,100],"useBorder":False,
          "fileFormat":"JPEG","quality":95,"filmTransparent":False,
          "otherSettings":"Retain each source scene's saved settings, including seed and color management."}
result={"dateUtc":datetime.now(timezone.utc).isoformat(),"status":"28_SELECTED_VIEW_SETTINGS_RECONSTRUCTED",
        "blenderVersion":bpy.app.version_string,"blenderBuild":bpy.app.build_hash.decode(),
        "renderScriptSha256":sha(PRIOR/"render_review.py"),"builderSha256":sha(Path(__file__)),
        "sourceScenes":scene_locks,"legacyReviewOverrides":settings,"views":views,
        "fixedComparisonOverrides":{"resolution":[1600,1200,100],"samples":128,"timeLimitSeconds":0,
                                    "useAdaptiveSampling":False,"seed":0,"useAnimatedSeed":False,
                                    "sameForBaselineAAndB":True,"requiresGate2ProductQaAndPrimeAcceptance":True},
        "limitations":["No new render or pixel equivalence is claimed.",
                       "Original receipts stored camera positions/lenses, not full matrices; temporary view orientation is reproduced from the observed script and runtime defaults.",
                       "Wider full-room and diagnostic views require a separately recorded manifest extension used identically for baseline/A/B."],
        "loadedModel":False,"savedScene":False,"rendered":False}
destination=ROOT/"evidence/r01/camera-parity-manifest.json"
assert not destination.exists()
destination.write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
lines=["# Camera and lighting parity — 28 selected r01 views","","2026-11-22 · preparatory manifest, no model loaded/saved/rendered.","", "All camera positions and lenses match the retained render receipts within 0.01 mm/0.00001 mm respectively. All six framing-r02 overrides are included. Full manual camera matrices use the original look-at algorithm and Blender 5.3 RNA defaults. Existing-camera matrices/DOF are from fresh r01 native snapshots. This reconstructs settings; actual comparison rendering is pending.","", "| Unit | View | Camera | Lens mm | r02 override | Fill |","| --- | --- | --- | ---: | --- | --- |"]
for view in views:
    camera=view["camera"]
    lines.append(f"| {view['unit']} | {view['label']} | {camera['sourceObjectName'].replace('|',' / ')} | {camera['settings']['lens']:.3f} | {'yes' if view['framingOverride'] else 'no'} | {'10 W / 0.36 m disk' if view['reviewFill']['enabled'] else 'off'} |")
lines += ["", "Baseline/A/B must use the same view manifest, scene light/world hashes, color management, visibility, render settings and seed. Original 12-second/32-sample images remain contextual references. Fixed comparisons will use identical controlled settings recorded in the JSON; no candidate-only exposure or fill changes.", "", "Source native scenes retain 141 North and 98 South lights. Their full settings and object transforms are retained in the native audit; world/light/collection hashes are carried in the manifest. The camera-only factory process created no native model derivative.", ""]
markdown=ROOT/"CAMERA_PARITY.md"
assert not markdown.exists()
markdown.write_text("\n".join(lines),encoding="utf-8")
print("CAMERA_MANIFEST_PASS "+json.dumps({"views":len(views),"framingOverrides":6,
      "maxPositionResidualM":max(v["positionReceiptResidualM"] for v in views),
      "maxLensResidualMm":max(v["lensReceiptResidualMm"] for v in views),
      "manifest":str(destination),"modelLoaded":False,"rendered":False}),flush=True)
