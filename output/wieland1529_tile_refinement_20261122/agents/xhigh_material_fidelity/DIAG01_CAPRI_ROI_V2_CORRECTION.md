# DIAG01 Capri Oyster — corrected photo-color evidence v2

**Independent reviewer worker-19 | 2026-11-23 UTC | original-source visual inspection completed**

## Decision

**WITHDRAW the v1 claim that all three original Capri source ROIs are grout-free.** ROI1 [1060,535,1470,675] visibly includes a vertical baked grout line, and ROI3 [1510,1140,1910,1280] a horizontal line. The identical old median #EAE5E2 was **insensitive to that contamination** and did not demonstrate clean source capture. V1 source and receipt remain **immutable and explicitly superseded for Capri ROI fitness**; Tones Emerald and Cozy Sage v1 evidence are not affected by this Capri correction.

**v2 result:** three newly inspected, strictly interior rectangles on **three different source photograph tile bodies**, with generous visible separation from grout, are feasible. No source photograph was warped, recolored, edited or used as a tile face. Separate first-party product photos give a consistent supplementary comparison. **PROVISIONAL PHOTO COLOR ONLY**; actual manufacturer albedo, genuine face variety, production lot, physically calibrated color, wet application, rendering authenticity and >93 all remain **unverified/not evaluated**.

| New original-image ROI | Pixel rectangle [L,T,R,B), in original 2500×2500 | Source tile location | Median sRGB8 | HEX | Visual condition |
| --- | --- | --- | --- | --- | --- |
| R1 | **[545,238,1015,555]** | Upper central tile interior | (234,230,227) | **#EAE6E3** | No visible grout/edge/background; approximate closest side clearance ≥97 px |
| R2 | **[1315,845,1835,1105]** | Central-right tile interior | (233,229,225) | **#E9E5E1** | No visible grout/edge/background; approximate closest clearance ≥117 px |
| R3 | **[875,1390,1505,1615]** | Mid-lower tile interior | (234,229,226) | **#EAE5E2** | No visible grout/edge/background; approximate closest clearance ≥140 px |

The direct image is the **first-party Floor & Decor 101487718 2500×2500 hero collage**, original:
https://i8.amplience.net/i/flooranddecor/101487718_capri-oyster-matte-porcelain-tile_display?fmt=auto&qlt=85

Verified exact original SHA-256: **f49281a6bd0723d8b60003ae406877bcb3760faed33cc04fb97ec0b3be193e16**.

DeltaE76 versus new R1 image-derived median: **0.641 (R2), 0.455 (R3)**. These are photo observations, not laboratory material measurements. Visual seam clearance is inferred only from the photographed tile positions; approximate tile extents are listed in the JSON receipt, not asserted physical body measurements.

## Independent retailer gallery crosscheck

The exact product page separately contains three single-body-on-white **retail photos**. Central swatches from each **[760,1010,1700,1430]** deliberately exclude white presentation margins and tile edges:

| First-party gallery photo | 2500×2500 original SHA-256 | Clean interior median sRGB8 / HEX |
| --- | --- | --- |
| [Gallery 1](https://i8.amplience.net/i/flooranddecor/101487718_capri-oyster-matte-porcelain-tile_1?fmt=jpg&qlt=85) | **c6c73e16d4b856fb5f263580bafb8b562bd9dc45208061d8f463ea97b53d6000** | (234,232,229) **#EAE8E5** |
| [Gallery 2](https://i8.amplience.net/i/flooranddecor/101487718_2?fmt=jpg&qlt=85) | **073d8154af3c37c7e5938028b868be946cafce01515eaab5fa0922e5460197fc** | (234,232,228) **#EAE8E4** |
| [Gallery 3](https://i8.amplience.net/i/flooranddecor/101487718_3?fmt=jpg&qlt=85) | **089b3182ef45515f832725df09c7311b2c2f1d50eb3e54bc6d214b8fde5c7379** | (234,232,228) **#EAE8E4** |

Gallery DeltaE76 versus first gallery median is **0.517 / 0.517**; all five other medians compared to new collage R1 are within **1.031** DeltaE76. That supports only *within-supplied-marketing-photo consistency*, never authentic manufacturer graphic identity or true lot-specific shade. The three gallery files are **not** verified distinct printed factory faces, even though pixel-different.

## Actual contacts and machine receipts

- [Original photo with three color-coded v2 bounding boxes + true cropped previews](DIAG01_CAPRI_ROI_V2_CONTACT.png), plus [JPEG](DIAG01_CAPRI_ROI_V2_CONTACT.jpg).
- [Three-gallery-photo reference contact with boxed safe tile-interior regions](DIAG01_CAPRI_GALLERY_V2_CONTACT.jpg).
- [Corrected complete v2 ROI source/photo/median/CIELAB/uncertainty JSON](DIAG01_CAPRI_ROI_V2_RECEIPT.json).
- [Reproducible read-only original-image ROI audit script](audit_capri_roi_v2.py).
- Unmodified [v1 JSON](DIAGNOSTIC_COLOR_ROI_EVIDENCE.json), its SHA-256 **ff9a20080da7c812cba4e0c4e73e4adbb955e9f76b62c949183200f9f77cd5d2**.

**Final status for this finite correction:** prior v1 joint-free assertion **INVALID/WITHDRAWN**; v2 visually inspected selected regions **JOINT-FREE**; color remains **PROVISIONAL PHOTO COLOR ONLY**, not COLOR UNCERTAIN/STOP on this narrow photo-repeatability check. No shader RGB is authorized through this review. Prime and sole Blender integrator worker18 must decide whether to adopt the new source evidence in any separately authorized uniform-color DIAG01; **the previous v1 ROI documentation must not be cited as verified clean**. No native .blend edits, tile mapping, rendered candidate or release claims made by worker19.
