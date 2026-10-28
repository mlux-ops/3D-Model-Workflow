"""Build scripts/sheet_annos_oven.json: move the duplex N-elevation oven graphics to the triplex oven height and
re-dimension the oven column. CPython. Usage: python -I build_oven_annos.py <drawer_panel_id> <door_panel_id>

Triplex cut-out: 8.960..12.941 on floor 6.6667 -> 2.293 / 6.274 above floor. Duplex floor 38.6667 ->
cut-out 40.960..44.941. A4 cell 40.960..43.345, A5 cell 43.368..44.941 (same split as the triplex region).
Before the move the duplex region sat at 40.633..44.615 (user's hand move), keynotes A4 at z 41.796, A5 at 43.859.
"""
import json
import os
import sys

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sheet_annos_oven.json")
N401 = 12578037
X = -548.895
DIM = 205917
DZ_REGION = 40.960 - 40.633          # +0.327 for the filled region, red cut-out lines and extra-fine lines
A4_NEW = (40.960 + 43.345) / 2.0     # 42.153
A5_NEW = (43.368 + 44.941) / 2.0     # 44.155
drawer_id = int(sys.argv[1]) if len(sys.argv) > 1 else None
door_id = int(sys.argv[2]) if len(sys.argv) > 2 else None

region_and_lines = [15498080, 15498058, 15498059, 15498060, 15498061, 15498062, 15498063, 15498064, 15498065, 15498066,
                    15498067, 15498068, 15498069, 15498070, 15498071, 15498072, 15498073, 15498074, 15498075]
spec = {
    "deletes": [18210962],                      # user's floor -> old panel bottom 1'-11" dim (panel is replaced)
    "moves": [{"id": i, "delta": [0, 0, DZ_REGION]} for i in region_and_lines] + [
        {"view": N401, "id": 15498056, "to": [X, 180.032, A4_NEW]},
        {"view": N401, "id": 15498055, "to": [X, 180.032, A5_NEW]},
    ],
    "dims": [],
    "texts": [],
}
if drawer_id and door_id:
    spec["dims"].append({"view": N401, "label": "401B oven column heights", "type_id": DIM,
                         "line": [[X, 176.66, 38.5], [X, 176.66, 47.6]],
                         "refs": [{"floor_at": [-552.5, 180.0, 38.667]},
                                  {"elem": drawer_id, "axis": "z", "sign": 1, "at": 40.952},
                                  {"elem": door_id, "axis": "z", "sign": -1, "at": 44.949},
                                  {"elem": door_id, "axis": "z", "sign": 1, "at": 47.4651}]})
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump(spec, fh, indent=1)
print("wrote", os.path.normpath(OUT), "dims", len(spec["dims"]))
