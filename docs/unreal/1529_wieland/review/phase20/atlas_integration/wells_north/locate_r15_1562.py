"""Find the R15 grid segment that contains the measured 1562 Wells parcel."""
import glob
import json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
P17 = Path("E:/Wieland1529_site_data/phase17/meshes_zone12_clean/P17RZ_777737.json")
j = json.loads(P17.read_text())
v = np.asarray(j["vertices"], dtype=float)
pv = np.asarray(j["pivot"], dtype=float)
p17lo = v.min(axis=0) + pv
p17hi = v.max(axis=0) + pv
r15offset = np.array([15482.32,5053.7,0.0])
raw = ROOT/"review/phase7/fit/raw"
result = []
for file in sorted(raw.glob("R15_PART_opaque_*.npz")):
    a=np.load(file)
    world=np.asarray(a["positions"],dtype=float) + r15offset
    low=world.min(axis=0)
    high=world.max(axis=0)
    xy_overlap=bool(np.all(high[:2]>=p17lo[:2]) and np.all(low[:2]<=p17hi[:2]))
    if not xy_overlap:
        continue
    tri=np.asarray(a["triangles"], dtype=int)
    # Faces completely within measured footprint XY, plus up to 15 cm margin.
    candidate=(np.all(world[tri][:,:,:2]>=p17lo[:2]-.15,axis=(1,2)) &
               np.all(world[tri][:,:,:2]<=p17hi[:2]+.15,axis=(1,2)))
    cent=np.mean(world[tri],axis=1)
    candidate_center=np.all(cent[:,:2]>=p17lo[:2],axis=1)&np.all(cent[:,:2]<=p17hi[:2],axis=1)
    result.append({"part":file.stem,"world_min":low.tolist(),"world_max":high.tolist(),
                   "faces_wholly_in_rect":int(np.sum(candidate)),
                   "faces_centroid_in_rect":int(np.sum(candidate_center)),
                   "triangles":len(tri),
                   "material_ids":sorted(set(a["material_ids"].tolist()))})
print(json.dumps({"target_bounds_world_cm":[p17lo.tolist(),p17hi.tolist()],"candidate_grids":result},indent=2))
