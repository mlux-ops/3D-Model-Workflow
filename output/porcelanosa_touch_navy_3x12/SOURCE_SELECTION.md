# Source selection: L'Antic Colonial (Porcelanosa) Touch Navy 3"x12", SKU 100333142

Fetched 2026-11-13. Product page: https://store.porcelanosa.com/us/touch-navy-3x12. Its HTML is saved as `references/touch-navy-3x12.html`.

## Facts from the page and the tech sheet

Tech sheet: `references/tech_100333142.pdf`. A dealer copy dated 28/01/2026 is `references/elit_E0103_Touch_Gloss_3X12_Navy.pdf`; its content is the same.

- Ceramic wall tile, gloss, BIII, not rectified, shade V4. The dealer copy says "considerable color changes between pieces".
- Format 3 19/128" x 11 13/16" x 43/128" = **80 x 300 x 8.5 mm**. "3x12" is the nominal size.
- Recommended grout: Colorstuk Rapid **Antracita** (dark). **No joint width is stated**, so 2 mm is assumed.
- Additional note: "Each box contains flat pieces and pieces with the various textures in a random percentage."
- The page's "Relief: No" attribute contradicts both the swatch and the angled photo, which show moulded textures. The textures are therefore modelled. The value is treated as a catalogue field that ignores the textured pieces.
- L'Antic Colonial describes the series as smooth pieces, lines, small squares or dots (web search summary of anticcolonial.com).

**Brochure:** the user asked for it, but no Touch collection brochure PDF was found. The searches covered Porcelanosa and L'Antic Colonial, retailer mirrors and issuu. The manufacturer's own product images and tech sheet below stand in for it. This is recorded as a limitation.

## Candidates

| file | px | view | decision | reason |
|---|---|---|---|---|
| `100333142_T.jpg` (store swatch) | 1920 x 1440 | frontal wall render, 8 courses, 2 pieces per course, neutral background | **ACCEPTED: colour, texture types, pitches** | The only frontal view of the textures. It is a 4-course block **repeated twice** (rows 0-647 equal rows 648-1295, mean abs diff 1.46/255, i.e. JPEG noise). That leaves 8 piece positions, and one diagonal-strokes face is placed twice, so there are **7 distinct faces**: 2 flat, 2 vertical lines, 1 grid, 1 dots and 1 diagonal strokes. The module is drawn 4:1 (nominal 3x12), not the real 3.78:1, so every crop is mapped onto 80 x 300 mm with separate x and y scales before measuring. The resolution is about 1.8 px/mm. |
| `tech_img_709.png` / `ac_100333142.jpg` | 709 x 709 | same render, smaller | REJECTED | Duplicate at lower resolution. |
| `100333142_01.jpg` (store) and `ac_L.AMB.004788.jpg` (L'Antic Colonial) | 1920 x 1440 | angled close-up of 4 colourways, navy at the left | **ACCEPTED: character only** | The dimple texture on navy, its scale and the wavy rows of highlights. Angled, so no geometry is taken from it. |
| `ac_L.AMB.001831.jpg`, `ac_L.AMB.900037.jpg` | 1440 x 1920, 1920 x 1440 | Touch Linen bathroom walls | **ACCEPTED: character only** | Horizontal half running bond, wavy glossy reflections and rounded non-rectified edges. A different colour, so not used for colour. |
| `ac_100333138.jpg`, `ac_100333141.jpg`, `ac_100333160.jpg` | 709 x 709 | Linen / Bottle / other colourway swatch renders | REJECTED | Other colourways. |
| `100333142_02.jpg`, `_03.jpg` | 986 x 737 | 33,822-byte placeholder | deleted | Not product images. |
| `P.AMB.002317.webp` (served by the page) | - | unrelated marble scene | REJECTED | Not this product; not downloaded. |

## Measurements: `source/piece_measurements.json`, from `source/extract_tiles.py`

Each unique piece was mapped onto 80 x 300 mm at 4 px/mm, high-passed, and run through an FFT for periods between 0.6 and 12 mm.

| texture | measured | modelled as |
|---|---|---|
| flat | no periodic peak; hp RMS 0.96-0.98 | glaze waviness and rounded edge only |
| vertical lines | peaks 1.97-3.03 mm, wave-vector 0 deg | grooves across the short side, spacing random 1.8-3.0 mm, slight wobble |
| grid | 2.24 mm along the length, 2.59 mm across | raised threads with recessed cells; cloth-like waviness |
| dots | 2.96-3.12 mm, four peaks about 60 deg apart | hexagonal spherical dimples, 3.0 mm pitch, 1.15 mm radius, wavy rows |
| diagonal strokes | 2.1-3.3 mm, wave-vectors about 25 and -59 deg | overlapping brushed scratch fields at about 115 and 31 deg |

Colour: the piece medians are sRGB (44-46, 63-65, 77-79), with a median of **(45, 64, 78)**. The swatch is a render, and its piece-to-piece spread (about 1 %) is narrower than a V4 shade implies. A 2.5 % per-piece tone spread is therefore **assumed**, not measured. In-piece clouding is taken from the two flat swatch pieces.

## Layout

**Vertical stack, pieces standing (80 wide x 300 tall).** The user's instructions on 2026-11-13 were "stacked pattern not common bond", then "use vertical stack". They override the swatch, which shows a horizontal half running bond. Maps and model pattern follow the user's layout; the swatch was used only for piece faces and textures. The texture rows above describe each piece in its own frame, long side first.
