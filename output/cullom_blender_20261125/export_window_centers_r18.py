import json
from collections import defaultdict
from pathlib import Path

src = Path("scene_coverage_Cullom_Phase1_R18_Adjacent_Context.json")
data = json.loads(src.read_text(encoding="utf-8"))
objects = data["scenes"][0]["objects_detail"]
groups = defaultdict(list)
for obj in objects:
    mark = obj.get("props", {}).get("window_mark")
    bounds = obj.get("bounds_world")
    if mark and bounds:
        groups[mark].append(bounds)

out = []
for mark, bounds_list in sorted(groups.items()):
    mins = [min(b[0][i] for b in bounds_list) for i in range(3)]
    maxs = [max(b[1][i] for b in bounds_list) for i in range(3)]
    out.append({
        "mark": mark,
        "center_in": [round((mins[i] + maxs[i]) * 0.5 * 39.37007874015748, 4) for i in range(3)],
        "size_in": [round((maxs[i] - mins[i]) * 39.37007874015748, 4) for i in range(3)],
    })

dst = Path("window_centers_r18.json")
dst.write_text(json.dumps(out, indent=2), encoding="utf-8")
print(json.dumps(out, indent=2))
