"""Append the duplex wall-oven entry to PROJECT_MEMORY.md and the README (binary CRLF append, control-byte rescan)."""
import os

ROOT = r"E:\Claude\3D-Model-Workflow\.claude\worktrees\mystifying-shaw-2cf4d2"
MEM = os.path.join(ROOT, "PROJECT_MEMORY.md")
README = os.path.join(ROOT, "output", "1527_wieland", "kitchens", "README.md")

MEM_ENTRY = r"""
## 1527 Wieland duplex wall ovens raised to the triplex height, oven columns rebuilt -- 2026-10-25

- User report: "I need the wall ovens in the duplexes to be the same height as the triplexes, I moved the ovens up in one unit". Measured instead of assumed: the triplex ovens (H7180BP / H7170BM, both units) sit 2'-3 1/4" above the floor, cut-out 2'-3 1/2" to 6'-3 1/4"; the duplex had no oven family at all (grey filled region + keynotes on the N elevation over a solid veneer panel), and the user had moved that panel and region to 1'-11" above the floor, 4 1/2" short of the triplex; the "1'-11"" on the triplex sheet is the tray-pull-out column, not the oven column. Decision: triplex position used, told the user.
- Finding: 401A had reverted to a single tall panel (18186803 / 18186804 present, the 18190303-13 split gone); rebuilt with the full split.
- Error: `CopyElements` of the two face-hosted Gola channels alone raised "Copying one or more elements failed", and `MirrorElements` of face-hosted copies left them on the source face (401B coordinates). Line-based placement (`NewFamilyInstance(Line, symbol, level)`) lays the L profile flat (facing +/-X, bbox rotated 90 deg); face placement (`NewFamilyInstance(face ref, line, symbol)`) works on 401B but 401A's mirrored in-place family refuses both symbol- and instance-geometry references ("Failed to create family instance on face"). Fix: copy ovens + channels together by pure translation per unit, 101B -> 401B and 101A -> 401A (101A is already the mirror); the channels then keep a face host and land exactly. Scripts `copy_translate.py` (used), `gola_duplex.py`, `gola_401A.py` (kept as the record of what fails).
- Error: `CopyElements` returns the copies in a different order from the source list; a zip-based check reported 2.4 ft deviations on correct copies. Fix: match each copy to its nearest translated source.
- Error: after `ChangeTypeId` to the black `11968200_USA_H7280BP_OBSW` / `11968190_USA_H7270BM_OBSW` types the bboxes differ by 0.036 ft from the triplex EDST-CLST families, so a 0.03 ft tolerance rolled the commit back once. Fix: 0.05 ft. Positions are identical to the triplex (z 40.281 / 42.683 = triplex 8.281 / 10.683 + 32).
- Error (route): three route calls blocked for 16-23 minutes with the ping dead while the owner's session was busy; one returned the ping JSON instead of its own result (reply mix-up after the block) and a script that printed "committed" without checking `Transaction.Commit()`'s status had actually been rolled back (a Cancel on a warning). Fix: every write script now reports `commit returned <status>`, deletes warnings in an `IFailuresPreprocessor`, and the apply was re-run. Prevention: never print "committed" from the transaction name; read the status; verify in the model afterwards.
- Error: the first probe for duplex ovens filtered Specialty Equipment by "H7" and found nothing; the truth was found by a bbox sweep of the oven bay (`probe_box.py`) and the elevation annotation (`probe_oven_annos.py`).
- Result: 401B ovens 18211854 (A4) / 18211852 (A5), Gola 18211855 / 18211856; 401A ovens 18211887 / 18211885, Gola 18211888 / 18211889; panels 401B 18211410 (drawer 39.0-40.952) / 18211411 (door 44.949-47.465), 401A 18211412-18211420 (full split incl. 18211414 drawer, 18211415 door); N elevation region/lines/keynotes moved up 0.327 ft, new dim 18211496 (2'-3 3/8" / 4'-0" / 2'-6 1/4"), AVENTOS text and legend row T2 edited. Checks `evidence/ovens/CHECKCAM_401B_oven_column*.png`, `CHECKCAM_401A_oven_column*.png`, `V_401B_N*.png`, `SHEET_ID11_ovens*.png`. Not saved or synced by Claude.
"""

README_ENTRY = r"""
## Duplex wall ovens at the triplex height (2026-10-25, later session)

Undo steps: `Duplex wall ovens at triplex height`, `Cabinet material scheme` (the panel rebuild), `Copy by translation`
(ovens + Gola), `Kitchen sheets ID1.0/ID1.1 annotation` (oven graphics), `Kitchen sheets text edit` (x2).
Measured before changing anything: triplex ovens at 2'-3 1/4" AFF (cut-out 2'-3 1/2" to 6'-3 1/4"); the duplex had
no oven family, only the grey region on the N elevation over a solid veneer panel, which the user had moved to
1'-11" AFF (the "1'-11"" on the triplex sheet belongs to the tray-pull-out column). Both duplex units now match the
triplex: `11968200_USA_H7280BP_OBSW` (A4) + `11968190_USA_H7270BM_OBSW` (A5) copied from the triplex instances by
translation (101B -> 401B, 101A -> 401A) and retyped black per the duplex schedule, with the two oven-column Gola L
channels (under the oven, over the oven) copied the same way; ids in `PROJECT_MEMORY.md`.
Oven columns rebuilt: drawer front 39.0-40.952 (1'-11 1/2"), 4'-0" opening, one lift-up door 44.949-47.465
(2'-6 1/4"); 401A, which had reverted to one solid panel, got its full split back (`scripts/panels_oven.json`).
ID1.1 N elevation: grey region, red cut-out lines and dims, A4/A5 keynotes moved up; new string floor -> drawer top
-> door bottom -> top reads 2'-3 3/8" / 4'-0" / 2'-6 1/4"; "AVENTOS HF LIFT-UP DOOR"; legend row T2 updated.
The user's own 1'-11" dim went with the panel it referenced. Two callouts on that elevation (laminate base, veneer
tall) were found moved out of the backsplash zone by the user and were left where they are.
Checks: `evidence/ovens/CHECKCAM_401B_oven_column*.png`, `CHECKCAM_401A_oven_column*.png` (eye-level from the
room), `V_401B_N*.png`, `SHEET_ID11_ovens*.png`; bay measurement in `logs/exec_log.jsonl` (probe_box, last run).
"""


def append(path, text):
    data = open(path, "rb").read()
    nl = b"\r\n" if data.count(b"\r\n") > data.count(b"\n") // 2 else b"\n"
    body = text.replace("\r\n", "\n").encode("utf-8").replace(b"\n", nl)
    with open(path, "ab") as fh:
        if not data.endswith(nl):
            fh.write(nl)
        fh.write(body)
    check = open(path, "rb").read()
    bad = sorted({b for b in check if b < 0x20 and b not in (0x09, 0x0A, 0x0D)})
    print("appended %d bytes to %s; control bytes: %s" % (len(body), os.path.basename(path), bad))


if __name__ == "__main__":
    append(MEM, MEM_ENTRY.replace("\n", "\r\n"))
    append(README, README_ENTRY)
