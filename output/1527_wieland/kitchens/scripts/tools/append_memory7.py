"""Append the island-delivery failure entry to PROJECT_MEMORY.md (binary CRLF append, control-byte rescan)."""
import os

ROOT = r"E:\Claude\3D-Model-Workflow\.claude\worktrees\native-revit-workflow-8fafd0"
MEM = os.path.join(ROOT, "PROJECT_MEMORY.md")
ENTRY = r"""
## 1527 Wieland islands: delivery rejected, six placement defects found by measuring -- 2026-10-25

- User report (one screenshot from the cooking side): "theres a lot wrong here. this being delivered to me is a failure." Confirmed errors, all mine, all in `scripts/build_island.py` / `add_gola.py`, measured with the new `scripts/probe_island_fit.py` (bounding boxes and solids of every placed family in the island's u/v/z frame):
  1. Blanco 443306 placed with refDir (VS,0,0): its 30 in length ran across the cabinet (v -2.25..27.75) and the bowl hung in front of the doors. Fix: refDir (0,1,0); sink now u 43.95..73.95, v 3..22.5.
  2. Talis N faucet spout reached toward the stools (+v); dispenser spout pointed along the run. Fix: faucet refDir (0,-VS,0), dispenser (-VS,0,0); both spouts now over the bowl (v 15.8 / 20.5).
  3. Gola L channels placed along +u sat 2.2 in proud of the fronts (v -2.2..0) and 1 in too low. Fix: line drawn along -u on a +1 island (+u on the mirrored one) puts the profile behind the front plane (v 0..2.2); lift value = profile bottom = BODY_H - GRIP + 0.05.
  4. Drawer fronts used the spec heights literally (8.5 + 20 = 28.5 in into a 27.9 in stack) with 3/32 in gaps, so the top front ran into the grip band and the channel had no gap to sit in. Fix: heights are proportions scaled into the stack with a GRIP-high gap per channel; the gaps are reported as `drawer_gaps` for add_gola.
  5. Miele G 5051 SCVi pushed to v 0.8 showed its plinth in front of the toe kick. Fix: front at TOE_R + PANEL + 0.05 (v 3.8).
  6. ISE disposal and Kohler filter point-placed without a level landed at world z 0 (-80 in): these families ignore MoveElement, INSTANCE_FREE_HOST_OFFSET_PARAM and have read-only elevation. Fix: host them on DirectShape faces (cabinet bottom; a 1 in "disposal mount" block at bowl bottom minus unit height). The Blanco offset parameter also does nothing: the sink is hosted on the sink cabinet's top-rail plane (z = BODY_H) to make it an undermount.
- Also found by a bounding-box sweep of each island volume: the original Kohler Decree sinks (401B 15414251, 401A 18183124) and eight `CLAUDE reveal strip` DirectShapes from the seam pass on the old duplex islands were still inside the new islands (one strip poked through the counter as a dot). Deleted with `scripts/delete_ids.py`.
- Tooling errors on the way: `View3D.CreatePerspective` + a hand-set crop exports a thumbnail (crop units are at the near plane), so `export_island_cam.py` duplicates a working perspective view and only replaces its orientation; the first camera positions were inside the west wall (the cooking aisle is ~4 ft) and showed floor tiles.
- Lesson (also in the user memory): measure every placed family numerically and look from where the user stands before calling a build done; an elevation anomaly I had dismissed as a "display artifact" was the real sink hanging through the doors.
- Checks: `evidence/CHECKCAM_<unit>_front_eye_v5|v6`, `*_front_low_v5`, `*_sink_top_v5`, `*_stool_side_v5|v6`. Warnings unchanged at 184.
"""


def main():
    data = open(MEM, "rb").read()
    body = ENTRY.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
    with open(MEM, "ab") as fh:
        if not data.endswith(b"\r\n"):
            fh.write(b"\r\n")
        fh.write(body)
    check = open(MEM, "rb").read()
    bad = sorted({b for b in check if b < 0x20 and b not in (0x09, 0x0A, 0x0D)})
    print("appended %d bytes; control bytes present: %s" % (len(body), bad))


if __name__ == "__main__":
    main()
