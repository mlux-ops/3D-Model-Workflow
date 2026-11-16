"""Offline-only inspection of existing measured 1533 and 1525 saved mesh receipts.

Reads shared source files; writes analysis only within wieland_north.
"""
import json
from pathlib import Path
import numpy as np

BASE = Path(__file__).resolve().parents[4]
NEAR = BASE / "review/phase20/nearby_detail/neighbours"
SHIFT = np.array([15482.32, 5053.70, 0.0])


def snapshot(name):
    data = np.load(NEAR / name)
    print("\nFILE", name)
    for k in data.files:
        a = data[k]
        print("  ", k, "shape", a.shape, "dtype", a.dtype)
    p = data["positions"] + SHIFT
    t = data["triangles"]
    m = data["material_ids"]
    print("  vertices", len(p), "triangles", len(t), "bbox", np.round([p.min(axis=0), p.max(axis=0)], 2))
    for slot in np.unique(m):
        q = p[t[m == slot]]
        print("  slot", slot, "triangles", len(q), "name", data["slot_names"][slot], "bbox", np.round([q.min(axis=(0, 1)), q.max(axis=(0, 1))], 2))
    return data


def main():
    for name in ["audit_current_1533_opaque.npz", "refit_opaque.npz", "audit_current_1533_glass.npz"]:
        snapshot(name)
    src = json.loads((NEAR / "audit_source.json").read_text())
    for rec in src["neighbours"]:
        if rec["object_id"] not in (780226, 781632):
            continue
        print("\nCOUNTY", rec["object_id"], "outline", rec["county_roof_outline_level_cm"], "parts", [p["part"] for p in rec["cached_parts"]])

    o=np.load(NEAR/"refit_opaque.npz")
    p=o["positions"]+SHIFT
    tri=o["triangles"]
    mat=o["material_ids"]
    limestone=p[tri[mat==2]]
    onfront=limestone[(limestone[:,:,1].max(axis=1)>-450)&(limestone[:,:,1].min(axis=1)<-350)&(limestone[:,:,2].min(axis=1)<500)]
    print("\nFRONT_LIMESTONE_TRIANGLES_BELOW_500",len(onfront))
    verts=np.unique(np.round(onfront.reshape(-1,3),2),axis=0)
    print("FRONT LIMESTONE unique vertices",len(verts))
    for floor,ceil in [(0,120),(120,220),(220,320),(320,450),(450,550)]:
        band=verts[(verts[:,2]>=floor)&(verts[:,2]<ceil)&(verts[:,1]>-450)]
        if len(band):
            print("LIMESTONE z",floor,ceil,"count",len(band),"unique x cm",np.unique(np.round(band[:,0],0)).tolist()[:190])
    glass=np.load(NEAR/"audit_current_1533_glass.npz")
    gp=glass["positions"]+SHIFT
    gt=glass["triangles"]
    gm=glass["material_ids"]
    for slot in range(1,5):
        q=gp[gt[gm==slot]]
        cent=q.mean(axis=1)
        print("GLASS SLOT",slot,"faces",len(q),"unique row centers",np.unique(np.round(cent[:,2],0)).tolist(),"x centers",np.unique(np.round(cent[:,0],0)).tolist()[:100])

    for slot in [2,6,7]:
        faceids=tri[mat==slot]
        from collections import defaultdict
        vertex_to_faces=defaultdict(list)
        for index,face in enumerate(faceids):
            for vertex in face:
                vertex_to_faces[int(vertex)].append(index)
        parent=list(range(len(faceids)))
        def find(i):
            while parent[i]!=i:
                parent[i]=parent[parent[i]]
                i=parent[i]
            return i
        for attached in vertex_to_faces.values():
            for idx in attached[1:]:
                parent[find(idx)]=find(attached[0])
        groups=defaultdict(list)
        for i in range(len(faceids)):
            groups[find(i)].append(i)
        comps=[]
        for f in groups.values():
            q=p[faceids[f]]
            a,b=q.min(axis=(0,1)),q.max(axis=(0,1))
            comps.append((len(f),np.round(a,1).tolist(),np.round(b,1).tolist()))
        comps.sort(reverse=True)
        print("SLOT_COMPONENTS",slot,len(comps), "TOP",json.dumps(comps[:32]))
    front=limestone[(limestone[:,:,1].max(axis=1)>-404)&(limestone[:,:,1].min(axis=1)<-359)&(limestone[:,:,2].max(axis=1)<280)]
    f=front.reshape(-1,3)
    for yi in [-402.57,-363.57]:
        target=f[np.abs(f[:,1]-yi)<1.5]
        print("ARCH_VERTEX_SLICE y",yi,"n",len(target),"x-z",json.dumps(np.round(target[np.argsort(target[:,0])][::max(1,len(target)//110),:][:,[0,2]],1).tolist()))


if __name__ == "__main__":
    main()
