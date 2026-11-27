# 2300 W Cullom - Block Survey: method and findings

**Status:** PRELIMINARY - FOR ZONING REVIEW. Issue date 11/17/2026. Data retrieved 11/16/2026.
**Subject:** 2300 W Cullom Ave, Chicago IL 60618. PIN 14-18-301-042-0000. RS-3, Ward 47. Corner lot at the NW corner of Cullom and Oakley, 32' x 86'.
**Purpose:** supports the Administrative Adjustment (AA) application. The main use is ask #1, the rear setback reduction from 24'-1" to 21'-8" under 17-13-1003-I ("typical yard on the block"). It also bears on ask #2 (open space on the garage roof deck) and ask #3 (front projection / front setback average, 17-2-0305).

> Dimensions derived from Cook County / City of Chicago GIS - approximate - to be field verified.

## Deliverables (this folder)

| File | Content |
|---|---|
| `G0.4 Block Survey Exhibit.pdf` | 24x36 sheet: 2025 aerial with parcels, footprints and dimension strings per lot (1" = 20'-0"), to-scale depth comparison, data table, findings, sources, title block |
| `G0.4 Block Survey Exhibit - 11x17.pdf` | Same sheet reduced to 11x17 (vector; use the graphic scale) |
| `Block Survey Data.xlsx` | Per-lot table, with formulas for medians, averages, the front-setback average and the subject-vs-typical comparison |

**Drawing set:** insert the sheet as **G0.4 - BLOCK SURVEY EXHIBIT** in `G:\Shared drives\SHB Jobs\26-030 2300 Cullom\5-Drawings\PDFs\Preliminary Set 2026-11-17\`. That folder did not exist yet when this was produced, so the sheet has not been copied there.

**Format reference:** the title strip copies the SHB vertical strip on the right edge used in job **25-006 1529 N Wieland**: project name, SIMPLE HOME BUILDERS INC. / GENERAL CONTRACTORS | ARCHITECTS, DATE, SHEET. Source: `25-006 1529 N Wieland\0-Applications\Applications\AA\AA Package\Wieland AA.pdf` (AA package, site plan sheet). Dimensions are in feet-inches as on that sheet. That package has no aerial block survey. A search of the other job folders (block / survey / aerial / exhibit / AA / variation / zoning) turned up no earlier block-survey exhibit, so the aerial layout is new.

## Sources

| Data | Source | ID / URL |
|---|---|---|
| Parcel polygons + addresses | Cook County GIS, current parcels | `https://gis.cookcountyil.gov/traditional/rest/services/parcel_current_beta/FeatureServer/0` |
| PIN / location check | Cook County Assessor, Parcel Universe (open data) | datacatalog.cookcountyil.gov, dataset `nj4t-kc8j` |
| Building footprints (primary) | Cook County GIS, 2022 building footprints (includes LiDAR height) | `https://gis.cookcountyil.gov/traditional/rest/services/buildingFootprint_2022/MapServer` |
| Building footprints (cross-check) | City of Chicago Data Portal, Building Footprints | data.cityofchicago.org, dataset `syp8-uezg` (data last updated 2015; many outlines date from 1998 aerials) |
| Aerial | Cook County 2025 orthoimagery | `https://gis.cookcountyil.gov/imagery/rest/services/CookOrtho2025/ImageServer` (exportImage, about 0.26 ft/px) |

All data are public. No account or key was used, and no Google imagery. The aerial is credited on the sheet as "Cook County 2025 Orthoimagery, courtesy of Cook County GIS".

## Method

1. Downloaded the parcels and both footprint sets for a box about 1,040' square centered on the subject. Coordinates are in Illinois State Plane East, US feet (EPSG:3435), and the City footprints were reprojected from WGS84.
2. **Lots studied (24):**
   - #1-10: the subject block face, the north side of Cullom from Oakley to Claremont.
   - #11-20: the facing block face, the south side of Cullom.
   - #21-24: context lots fronting Oakley and Claremont, used for the reversed-corner check.
3. **Lot width and depth:** taken from each parcel's minimum rotated rectangle.
4. **Building measurements:**
   - Each footprint is clipped to its parcel and projected onto the lot's depth axis. Front = the street the lot faces.
   - The largest footprint is the **principal building**. Others are **accessory** (garages).
   - Front yard = front lot line to the front-most point of the principal building.
   - Rear yard = rear-most point of the principal building to the rear lot line.
   - Also recorded: the front-to-back extent of all buildings, and the open yard between the house and the garage.
5. **Statistics:** "typical" = the **8 interior 25' x 124' lots on the subject block face (#2-9)**. A wider set adds the 6 valid 124' lots on the facing block face (#12-17).
   - Excluded: #18-20, where the Cook County footprint merges house and garage into one polygon.
   - Excluded: the 86' corner and split lots, which are reported separately.
6. **Footprint source:** Cook County 2022 is primary. It matches the 2025 aerial. The City 2015 outlines miss the 2010s rebuilds at 2312-2320 W Cullom: they show the old houses, about 52-60' deep, where today's buildings are about 80' deep. The City values stay in the xlsx as a check column.
7. **Scripts** (scratchpad; Python venv with requests / shapely / pyproj / matplotlib / pillow / openpyxl / pymupdf). Folder: `C:\Users\ckh\AppData\Local\Temp\claude\662574be21005a94\77c81f7d-6b0c-4866-8aba-b0f958c45568\scratchpad\blocksurvey\`
   - `fetch.py`: download
   - `analyze.py`: measurements
   - `rows.py`: table
   - `make_xlsx.py`: spreadsheet
   - `make_sheet.py`: PDFs
   - Raw data: `data\`

## Key numbers

| Item | Value |
|---|---|
| Typical lot (block face, #2-9) | 25' x **123'-11"** (all 8 identical). Subject is 86' = **69%** of that depth |
| Typical principal building depth | median **79'-2"**, average 70'-11", range 47'-1" to 80'-1". Both faces: median 77'-8" |
| Typical rear yard (rear lot line to house) | median **34'-0" = 27.5%** of lot depth, average 41'-11" (33.8%), range 32'-8" to 66'-1". Both faces: median 35'-7" (28.8%) |
| Open yard between house and garage (124' lots) | median **9'-4"**. Garages sit in nearly every rear yard; all buildings together span a median 112'-2" of the 124' |
| Subject house depth | by right **47'-11"** (86 - 14 - 24'-1"); with AA **50'-4"** = 64% of typical; as designed **53'-3"** incl. 3'-0" front projection = 67% of typical |
| Subject rear yard requested | 21'-8" = **25.2%** of 86' |
| Twin 86' corner lot on the block (2324 W Cullom) | house 47'-2" deep, rear yard 30'-4" |
| Split lots behind the corners (4310 N Oakley, 4311 N Claremont, 32' x 38') | rear yards about 1'-10" and 5'-0" |
| **Front setback: average of the 2 nearest Cullom lots (2304, 2306)** | **11'-9"** to the front-most mapped structure (Cook 2022, includes porch / steps); **17'-4"** to the main wall / roof line (City 2015, which matches the 2025 aerial for these two unchanged buildings). The design assumes 14'-0" |

## Findings for the AA letter (draft wording, subject to field verification)

- The lots on the subject block face are typically 25' wide by about 124' deep. The subject lot, at 32' x 86', is only 69% as deep. It was split from the original 124' corner lot, and the remaining 32' x 38' parcel (4310 N Oakley) now lies between the subject and the alley. The subject therefore has no alley access and an unusually shallow buildable depth.
- The principal buildings on the 124' lots are typically about 79' deep (median of 8). With the requested 21'-8" rear setback, the new house would be about 50'-4" deep (53'-3" including the 3'-0" front projection), roughly two-thirds the depth of the typical house on the block.
- The requested 2'-5" reduction adds only 2'-5" to a house that is still about 26-29' shallower than its neighbors. It does not let the house extend beyond the rear building line established on the block. The rear wall stays about 64' from Cullom, against about 90' for the neighbors.
- Measured as a share of lot depth, the typical rear yard on the block is about 27.5% (median), so the block's houses sit at or just behind the 28% line. The requested 21'-8" is 25.2% of the subject lot's depth.
- Almost every rear yard on the block is occupied by a detached garage, leaving a median of only about 9'-4" of open yard between house and garage. The proposal puts its required open space on the garage roof deck (about 400 SF usable against 225 SF required). That is in keeping with how rear yards on this block are actually used (supports ask #2).
- The other shallow, split corner parcels on this block (4310 N Oakley, 4311 N Claremont) have rear yards of only about 2-5'. The comparable 86' corner lot at 2324 W Cullom has a 47' house.
- The two nearest Cullom-facing lots (2304, 2306) have front porches / steps about 11'-9" from the front lot line on average, with main walls about 17'-4" back. The surveyor should measure both. That number sets the required front setback and the case for the 3'-0" front projection (ask #3).

## Does the data support AA ask #1?

**Partly. The argument is strong on lot and house depth and weak on the literal "predominant yard depth" test.**

- **Supports the request:**
  - The neighboring lots are much deeper (124' vs 86').
  - The neighboring houses are much deeper (about 79' vs 50'-4").
  - Rear yards on the block are about 27.5% of lot depth. As a percentage that is close to the requested 25.2%, and 5 of the 8 lots are at or below the 28% standard.
- **Weakens the request:** 17-13-1003-I allows the reduction only to "match the predominate yard depth of existing buildings on the block." Measured in feet, the typical rear yard on the block is about 34', deeper than 21'-8". No 124' lot on the block face has a rear yard under 32'-8".
  - If the Zoning Administrator reads the test in absolute feet, this data does not show a predominant rear yard of 21'-8" or less.
  - The application should therefore lead with the percentage / building-line argument and the shallow-lot condition.
  - Keep the fallbacks the zoning review already lists in mind: a ZBA variation (17-13-1101-B; the shallow split lot is a good hardship), or shortening the house 2'-5" to drop the ask.
- Ask with DPD Zoning at the pre-application meeting which measure they accept.

## Reversed-corner context

- The lot directly north of the subject, **4310 N Oakley (PIN 14-18-301-041), fronts Oakley.** Its Oakley front line continues the subject's Oakley street-side line, so the reversed-corner condition (17-17-02148, 17-2-0309-B) **appears to apply**.
- Consequences:
  - The Oakley side setback may need to be at least 50% of the front yard on 4310 N Oakley. That lot's building is about 7'-5" from Oakley per GIS, which gives about 3'-8". Verify.
  - Check the rule that no accessory building may be within 5' of a rear lot line that abuts the side lot line of an RS-3 lot. The proposed attached garage runs to the rear line.
- The west corner has the same pattern: 2324 W Cullom (86') with 4311 N Claremont behind it.
- An east-west public alley (about 16', per the gap between parcels) runs behind the 124' lots and behind 4310 N Oakley, but it does not touch the subject lot.

## Caveats

- All dimensions are GIS-derived, roughly +/- 1-3 ft. Parcel polygons are not a survey, and footprints are traced from aerials and LiDAR, with roof eaves and lean.
- Field verification by the owner's representative and the surveyor is required before filing.
- The Cook 2022 footprints include enclosed and roofed porches, and some stoops / decks. Zoning measures setbacks to the building wall, and open porches, stoops and decks can be permitted obstructions. As a result:
  - Front yards in the table are conservative (small). This is the main reason for the 11'-9" / 17'-4" spread.
  - Building depths may be slightly overstated where open rear porches are mapped (for example 2310 W Cullom).
- #18-20 (2319 / 2323 / 2325 W Cullom) are excluded because the GIS merges the house and garage. The mirror corner 2301 W Cullom is shown as mapped, with its building running to about 0' from the rear line. The City 2015 outline gives that house 56'-8" with a 19'-2" rear yard.
- Lot depths from GIS differ slightly from record dimensions (subject 86.1' GIS vs 85.99' survey). Use the plat of survey for the subject.
- "Block" here means the subject block face (north side of Cullom, Oakley to Claremont). Confirm with DPD whether they want the facing block face included as well; numbers for both are in the xlsx.
