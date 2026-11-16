# North Wieland | Phase 20 atlas-to-scene handoff

Research cutoff: **2026-11-15**. Coverage: both sides of North Wieland between Burton and North Avenue (City atlas 1500 block); photographic evidence may cross the southern project edge only as a separately labeled context observation. This is a private factual architecture schedule, not a certified 2026 as-built survey. Source photographs are held at the original read-only atlas location. No original photographs, textures, or externally distributed source images are included here.

## Files

- `north_wieland_gis_schedule.csv`: all **29** City 2025 source footprint records in the 1500 block, explicit GIS IDs and coordinates; duplicates/rear parts are kept for audit and do not imply 29 facades.
- `north_wieland_photo_evidence.csv`: atlas collector records with exact relative source filenames, SHA-256, source URLs, capture/publication dates where supported, unknown/right flags, and proposed scene county-ID match.
- `ARCHITECTURE_AND_GEOMETRY.md`: architecture observation schedule, conditional implementation recipes, measurement precedence, QC protocol and source/condition holds.
- `QC_AND_HANDOFF.md`: offline crosswalk test results, review requests, and current integration disposition.

## Source roots

Atlas: `C:/Users/cowey/Downloads/Wieland + Wells — Façade Atlas _ Agent Handoff-20261116T023622Z-1-001/Wieland + Wells — Façade Atlas _ Agent Handoff/`.

Repository: `E:/Claude/3D-Model-Workflow/.claude/worktrees/1529-wieland-scene-plan-e84a03/`.

The atlas collector's full 16-row source list is `research/wieland_north/manifest.csv`; GIS is `research/gis/coverage_inventory.csv`; existing Unreal offline county receipt is `docs/unreal/1529_wieland/review/phase20/nearby_detail/building_evidence.csv`. Exact installed actor paths/transforms require a prime-exported Unreal read-only snapshot and cannot be certified by this report.

## Ownership and hard holds

This folder belongs to the north-Wieland zone worker. The identity/GIS worker decides physical ID aliases and definitive ownership at ambiguous boundaries. No new geometry should replace either historically represented **1527** or **1531** residence until physical demolition is established; both have 2026 permits but lack conclusive field removal evidence. Keep **1525** distinct from **1527**. **1533–1537** is a City single-polygon address range and appears as one continuous brick-and-arcade primary frontage; exact legal unit partitions remain subject to the identity worker's ruling. **1529 N Wieland** remains the designed project building in Unreal even though the photographic atlas excludes it.
