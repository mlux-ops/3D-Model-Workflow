# Bed-wall setting-out dimensions — HOLD, 2026-11-19

Requested: heights of horizontal trim and positions of vertical trim relative to finished floor, ceiling and side walls on all three primary bedroom walls.

## Verified
Fresh document discovery 0f5853da-1a73-4dcf-b7bd-efdc510047c4 confirms Belmont 25-012, session757b186f-3d69-41f0-8a59-587e86130d17, Revit2025 PID34520, release3f41f299be45. Document was already modified; no changes/save/sync performed.
Current casework bounds query07a6a817-36e3-45c0-abd2-b967fabb9d4a confirms R06 Simplex and Penthouse overall envelopes unchanged. These do not identify each rail/stile or finished-face datums.
Simplex parameters query377c5327-82fe-408c-8703-41f9e344f58e has no layout/rail-height/stile-spacing dimensions.
All4237 existing dimension elements read via supported pagination; none belong to the basement dedicated bed-wall view dependent list. Standard geometry inspection returns face areas/normals/stable references but no face origins/edge coordinates.

## Supported alternatives attempted
- OST_Lines category query, initial500 and next500, both fail serializer on unbound curves: a65289c8-25c8-41e8-baa5-d20e025c49e1 and1987bcaa-96ee-43b3-9ed4-d4716d57b93d. Did not alter installed integration or enable compiled execution.
- Native desktop export considered as a read-only route to exact vector geometry. CUA selected actual Revit window4657146, but AX unavailable and screenshot shows Chrome Remote Desktop instead of Revit. No blind input or export action performed.
- Source-file lookup typo Util.cs: actual Util implementation is in Core.cs, located and read; no repository edit.

## Exact missing information
For basement, second-floor and fourth-floor bed walls: horizontal rail lower/upper or centerline Z coordinates; vertical stile left/right or centerline X coordinates; verified corresponding finished-floor, ceiling and side-wall-face coordinates. Basement also lacks isolated trim envelope. Neither screenshot pixels nor view crop bounds can supply verified construction dimensions.

## Deliverable status
R06, same Library item libfile_d3bbeef37dd88191a254503c3f8d541e version5, remains current. No misleading R07 PDF issued. Need a measured native/DXF/DWG export of these three clean elevations with finished-floor, ceiling and wall faces present, or explicit dimension strings supplied from Revit. This would permit exact setting-out dimensions without changing the production model.
