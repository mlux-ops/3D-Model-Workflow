# 1529 N. Wieland | R22/R23 walkthrough implementation

These are real UE5.9 LevelSequence assets installed in the furnished Phase21 Unreal project, not just JSON candidates. Owner directive: prioritize implementation, no unrelated reviews or performance tests.

## Actually installed and saved cinematic sequences

| Route | Native 30 fps frames | Duration | UE asset name under /Game/Wieland1529/Furnishing/Phase21/Walkthroughs |
| --- | ---: | ---: | --- |
| North R22 basement-first-second | 6714 | 223.80 s | LS_P21_North_R22_B1F2F_Furnished |
| South R22 third-fourth-roof (retained) | 5215 | 173.83 s | LS_P21_South_R22_3F_4F_Roof_Furnished |
| South R23 smooth landings (preferred) | 5215 | 173.83 s | LS_P21_South_R23_3F_4F_Roof_Smooth |

Source paths are separately saved in owner_review/paths:
- North Triplex R22 Furnished Basement First Second.json
- South Penthouse R22 Furnished Third Fourth Roof.json
- South Penthouse R23 Furnished Smooth Landings.json

Original R14/R15 route JSON, PNG archives, completed review MP4s, production map and original four interior maps were not changed.

Native saved content verified in:
- R22N2_NORTH_NATIVE_SEQUENCE_SAVED_RESULT.json — 6714 native frames.
- R22S3_SOUTH_NATIVE_SEQUENCE_SAVED_RESULT.json — 5215 native frames.
- R23S2_SOUTH_SMOOTH_NATIVE_SEQUENCE_SAVED_RESULT.json — 5215 native frames.

Three new saved cinematic uasset files, 4,302,357 bytes total, were copied independently and SHA-256 checked in recovery/R23_NATIVE_FURNISHED_WALKTHROUGH_SEQUENCES_20261116.

## Applied fixes

North R22: 30 original stair/bathroom waypoints get camera-facing updates. Both stair runs follow original waypoint travel directions for gaze; all 279 original XYZ, segment ownership, route speed and pauses remain exactly unchanged. Bathroom source camera targets moved down from historic approximate above-sink estimates to true native sink model elevations: main lavatory Z612.19, secondary basin Z619.76. Existing rec/laundry focus retained.

South R22: 49 original stair/bathroom waypoint look changes. Both source 3F-to-4F and 4F-to-roof riser runs now carry explicit walking-direction yaw and low eye pitch. Early guest-bath gaze aims at actual fixture native Z920.44 and existing countertop first-hit. All original 412 owner XYZ and total 173.83-second duration retained.

South R23: removed two exact old backtracking landing points (old R22 indices 220 and 377). Retained direct endpoint gaps are approximately 5.15 cm and 10.69 cm at virtually equal modeled elevations, with no invented new XYZ. Its 410 points produce exactly 5215 native frames, retaining total 173.83 seconds. The recovered walking time was assigned to the existing fourth-floor bathroom focus, which now holds its first stage 4.733333 seconds instead of 3.2 seconds.

Existing original lighting level is intentionally not streamed in the isolated unit-copy authoring world, so native sequence camera exposure keys were created from documented original Phase14 lighting values, indoor EV100 9 and outdoor 14.644, plus the route's existing local EV overrides. No lighting or postprocess asset modification was made.

## Physical path and release limits

North R17/R18 recorded real original Wall114 low-body contact, tread support failures and no approved nearby alternate through basement-to-first stair. Its first-to-second stair also includes an unsupported reverse original move. These original XYZ points were NOT moved and North R22 cannot be claimed a fully walkable pedestrian trajectory.

The North rear bathroom source combined static door leaf+jamb remains closed and original body route 165-166-167 intersects it. The combined mesh was NOT rotated or hidden to create a fictional opening. South R23 short source-endpoint splices also do not establish an independent human-sized capsule certification.

No corrected native R22/R23 MP4 film is claimed. The saved UE LevelSequences run at native 30 fps as original; an accepted new 1920x1080 Unreal render must be encoded to constant 23 fps without altering walking duration. Original R14/R15 release holds and final r3 upload gate remain in force.

The user-facing editor was controlled through supported Epic localhost Python remote execution. No console text entry, foreground window activation, Save All, full-building performance campaign, or scene review was performed. The current editor world after authoring is the saved South Penthouse Phase21 interior copy; original production map remains unchanged.

Furnished master level: /Game/Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished.
