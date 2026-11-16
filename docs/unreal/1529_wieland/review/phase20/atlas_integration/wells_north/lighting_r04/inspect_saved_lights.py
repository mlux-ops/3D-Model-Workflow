"""Offline, read-only summary of saved lights, ceilings and Phase11 room maps."""
from collections import Counter, defaultdict
from pathlib import Path
import json, csv
import math
import statistics
import numpy as np
from scipy.ndimage import label as cc_label

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[4]
snap = json.loads((BASE / "review/phase20/atlas_integration/ue_snapshot_20261115.json").read_text(encoding="utf-8"))
actors = snap["actors"]
can = [a for a in actors if "Recessed_Can_Light" in a["label"]]
recessed = [a for a in actors if "recessed" in a["label"].lower()]
light = [a for a in actors if "light" in a["class"].lower() or any("light" in str(c.get("component","")).lower() for c in a["components"])]
ceiling = [a for a in actors if a["label"].lower().startswith(("ceilings_","ceilings "))]
def level(a):
    return a["path"].split(".",1)[0].rsplit("/",1)[-1]
def counts(aa):
    return dict(Counter(level(a) for a in aa))
def units_by_floor(aa):
    d=defaultdict(list)
    for a in aa:
        z=a["loc"][2]
        floor=min(((-152.4,"B"),(203.2,"1"),(528.3,"2"),(853.4,"3"),(1178.6,"4"),(1524,"R")),key=lambda q:abs(z-(q[0]+315)))[1]
        d[(level(a),floor)].append(a)
    return [{"level":level,"floor":floor,"n":len(group),
             "z_modes":Counter(round(a["loc"][2]/5)*5 for a in group).most_common(10),
             "x_minmax":[min(a["loc"][0] for a in group),max(a["loc"][0] for a in group)]}
            for (level,floor),group in d.items()]
print("ACTORS",len(actors),"CAN",len(can),"RECESSED",len(recessed),"LIGHT",len(light),"CEILING",len(ceiling))
print("CAN_LEVELS",json.dumps(counts(can),indent=2))
print("RECESSED_LEVELS",json.dumps(counts(recessed),indent=2))
print("LIGHT_LEVELS",json.dumps(counts(light),indent=2))
print("CEILING_LEVELS",json.dumps(counts(ceiling),indent=2))
print("CAN_FLOORS",json.dumps(units_by_floor(can),indent=2))
print("CAN_CLASSES",Counter(a["class"] for a in can))
print("CAN_TAGS_SAMPLE",[(a["label"],a.get("tags"),a["loc"]) for a in can[:4]])
print("CEILING_SAMPLE",json.dumps([{"label":a["label"],"level":level(a),"loc":a["loc"],"mesh":a["components"][0].get("mesh") if a["components"] else None} for a in ceiling[:12]],indent=2))
for f in ("L","1","2","3","4","R"):
    p=BASE/f"review/phase11/paths/map_{f}.json"
    m=json.loads(p.read_text(encoding="utf-8"))
    cells=np.asarray(m["cells"],dtype=object)
    blocked=np.asarray([[c[0] for c in row] for row in m["cells"]])
    h=np.asarray([[float(c[1]) if c[1] is not None else np.nan for c in row] for row in m["cells"]])
    valid=(blocked<0)&(np.isfinite(h))&(np.abs(h)<14)
    comps,n=cc_label(valid,structure=np.array([[0,1,0],[1,1,1],[0,1,0]]))
    sizes=Counter(comps[valid].tolist())
    print("FLOOR",f,"grid",cells.shape,"free",int(valid.sum()),"components",n,"large",sizes.most_common(18))
    print("labels_first",m["labels"][:20])
probes=(BASE/"review/phase11/paths/triplex_move_probe.json",BASE/"review/phase11/paths/penthouse_move_probe.json")
for p in probes:
    j=json.loads(p.read_text(encoding="utf-8"))
    print("PROBE",p.name,"keys",j.keys())
    cs=j.get("clearances",[])
    print("CEILINGS_IN_PROBE",Counter(c.get("up_on","NONE") for c in cs).most_common(10))
