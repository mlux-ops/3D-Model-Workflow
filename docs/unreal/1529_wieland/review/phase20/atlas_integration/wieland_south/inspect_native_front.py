"""Read-only structural inspection of 1448 original and generated facade triangles."""
import json
from collections import Counter
from pathlib import Path
import numpy as np

BASE = Path("E:/Wieland1529_site_data/phase20/nearby_detail")
for path in (BASE / "meshes_clean/ND_785705.json", BASE / "meshes_facade/NDF_785705.json"):
    data = json.loads(path.read_text())
    v = np.asarray(data["vertices"], dtype=float)
    t = np.asarray(data["triangles"], dtype=int)
    m = np.asarray(data["tri_mat"], dtype=int)
    tri = v[t]
    cent = tri.mean(axis=1)
    norms = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    lengths = np.linalg.norm(norms, axis=1)
    norms = np.divide(norms, lengths[:, None], out=np.zeros_like(norms), where=lengths[:, None] > 1e-8)
    print("\n", path.name, "triangles", len(t))
    print("mat", dict(Counter(m)))
    front = cent[:, 1] < -1200
    for idx in np.where(front)[0]:
        if path.stem == "NDF_785705" and idx > 120:
            break
        print(f"{idx:4d} m{m[idx]} cen {cent[idx].round(1)} norm {norms[idx].round(2)} yz {tri[idx,:,1:3].round(1).tolist()}")
    print("front triangle count", int(front.sum()))
    for mat in np.unique(m):
        mask = front & (m == mat)
        if not mask.any():
            continue
        part = tri[mask]
        print("front mat", mat, "tri", int(mask.sum()),
              "bounds", part.reshape(-1, 3).min(axis=0).round(2),
              part.reshape(-1, 3).max(axis=0).round(2),
              "normal mostly ±Y", int((abs(norms[mask,1]) > .95).sum()))
