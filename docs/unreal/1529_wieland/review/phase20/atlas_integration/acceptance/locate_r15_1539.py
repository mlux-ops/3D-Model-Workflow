import numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[4]/'review/phase7/fit/raw'
target=np.array([-1198.47,-9992.72])
shift=np.array([15482.32,5053.7,0])
for f in sorted(root.glob('*.npz')):
 d=np.load(f); p=d['positions']+shift
 if len(p)==0:continue
 near=(np.abs(p[:,0]-target[0])<2000)&(np.abs(p[:,1]-target[1])<2400)
 if near.any():
  print(f.stem,'near_verts',int(near.sum()),'bounds',np.round(p.min(axis=0)).astype(int).tolist(),np.round(p.max(axis=0)).astype(int).tolist(),'near_z',np.round(p[near,2].min()).astype(int),np.round(p[near,2].max()).astype(int),'slots',np.unique(d['material_ids']).tolist())
