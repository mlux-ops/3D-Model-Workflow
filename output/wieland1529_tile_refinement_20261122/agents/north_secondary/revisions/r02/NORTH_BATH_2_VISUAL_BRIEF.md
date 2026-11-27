# North Bath 2 — compact native visual brief

**Revision 02 • study only • integrator-owned task copies**

**Implementation hold:** all Soreno flooring remains unauthorized because current MSI website and official static flyer contradict each other on DCOF/PEI/variation. Keep the existing room floor in initial wall studies and label it baseline/unresolved. Cozy Dove 05218 versus Piemme Homey 05218A needs ELM supplied-revision confirmation before material authorization. Proposed palette entries below are design intent, not permission to bypass these holds. See SOURCES.md P2-HOLD.

Purpose: replace the divided orange/white tub composition with an integrated enclosure and a restrained connection to the existing pale vanity. See SCHEMES.md for design reasoning and SOURCES.md for exact links.

## Fixed source and limits

Use the corrected North r01 file identified by SHA-256 76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d. Preserve all geometry, fixtures, stone/vanity materials, mirrors, corrected transforms and cameras/lights. Room planning bounds in metres: X [-13.862,-12.294], Y [20.188,22.422], Z [5.283,8.103]. These are scene bounds, not construction dimensions.

Existing assignments: Tones Copper + Tones Sandstone niche on IFC | IfcWall | 12459747. White controls host IFC | IfcWallStandardCase | 12459687 currently reports MI_WhiteDove_OC17_Eggshell. Apply proposed wet finishes only to confirmed local faces. Existing long pale strip is a real recessed niche: measure and retain its opening, back, sill, head and side returns.

Static bounds also identify IFC | IfcWallStandardCase | 15501471 beside the tub, Z 5.2832 to 6.5024 m, approximately 48 inches high. Do not infer three full-height solid enclosure walls. Follow actual heights of every wet face and cap; preserve glazing and all partial-height boundaries.

Preserve white tub, pale cabinet/white basin, Hansgrohe chrome fixtures and current Milan/base lights. Native Waterworks-named tub measures approximately 60 x 32; live schedule Duravit 700332000000090 says 59 x 29.5. Flag this; do not modify tub geometry.

## Two candidates

| Attribute | N2-A — recommended | N2-B |
|---|---|---|
| Wet walls + all niche faces | MSI Cordova Avorio NCORAVO2448-3D, 24 x 48 matte | ELM Cozy Dove 05218, 60 x 120 cm / 24 x 48 Natural Rectified, nominal 9.5 mm |
| Visual reading | Warm, subtle horizontal travertine grain | Cool grey mineral plaster, fine clouding |
| Orientation | 48-inch direction horizontal, stacked | 48-inch direction horizontal, stacked |
| Joints in study | 3.175 mm tonal warm beige | 3 mm tonal grey; catalog suggests 2 mm, final setting detail pending |
| Dry floor | Soreno Ivory NSORIVO2424, 24 x 24 matte | Same |
| Bounded vanity wall | Soreno Ivory NSORIVO2448, 24 x 48 matte, from existing baseboard top to ceiling | Same |
| Exposed termination | Color-coordinated real profile/protected miter; height unresolved | Same principle in Dove tone |

Use existing niche sill/head as measured course datums; do not alter geometry to fit nominal tile. Balance long-wall cuts, starting with two similar widths from 48-inch stock instead of 48 plus tiny end strips. Carry horizontal levels around corners. Keep a real flexible joint at plane changes and tub junction.

The shared floor material has regional masks. Isolate Bath 2's exact mask/face region; never replace the global shader by its primary-bath material name. Floor module is centered within this room after threshold/vanity boundaries are verified.

## Required image set and acceptance checks

1. Baseline and A/B at native North-Bath-2-shower.jpg camera; same light/exposure.
2. Baseline and A/B at renders-r02 North-Bath-2-vanity.jpg camera.
3. Niche close-up showing real depth, returns, sill drainage direction, joints and corner protection; exact assembly unresolved.
4. Controls-wall/corner crop and a grazing-light tile crop.
5. Floor-to-wall/threshold crop demonstrating isolated regional material change.

Do not sell the result with new lights, props, wood cabinetry or changed fixture finishes. A later 3000 K/high-CRI note is a proposal only. Do not use the MSI multi-tile swatch as a face texture: obtain clean separate faces. ELM's single downloaded face is a starting reference, not proof of non-repetition.

Record all face/material/mask changes and texture sources; confirm no geometry/fixture transform change; pack/reopen each saved candidate. Gate status stays DRAFT until critic and technical QA inspect actual outputs, Deep Research is dispositioned and prime signs off.

Built reference images to keep beside the comparison: Life House 16b, Sandbjerg 43, Magnolia 2/4 and Santa Monica guest shower. Transfer their controlled material hierarchy and architectural recesses; retain this room's actual fixtures and limits.

