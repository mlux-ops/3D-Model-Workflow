"""Write the integrator's inspected source-image disposition from immutable capture receipts."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source_candidates/r01"
capture = json.loads((SOURCE / "image_capture.json").read_text(encoding="utf-8"))
metadata = json.loads((SOURCE / "image_metadata_review.json").read_text(encoding="utf-8"))
assert len(capture["assets"]) == 15
assert len(metadata["assets"]) == 15
assert all(row["status"] != "CAPTURE_FAILED" for row in capture["assets"])
NOTES = {
    "milestone_sand_2448_face03": ("One clean rectangular product-face image", "2504x1252; no visible border or grout. One observed face, not a face pack; filename 03 does not establish three available faces."),
    "milestone_sand_2424_face09": ("One clean square product-face image", "1252x1252, separate from the 24x48 URL. This is useful format-specific evidence for the proposed Sand square floor. Filename 09 does not establish nine faces; use, calibre and repeat QA remain open."),
    "milestone_dustblue_2448_face04": ("One clean rectangular product-face image", "2504x1252. Exact product-page SKU is 1104437; the separately reported 1102472 brochure conflict still needs product QA. One observed face only."),
    "msi_soreno_ivory_2448_reference": ("Installed-layout graphic with grout", "805x805, three staggered rows containing full and partial rectangles. Each full rectangle occupies only roughly 535x267 pixels. It is not a clean single face or a proven set of distinct faces; do not map the entire board onto one 24x48 body."),
    "msi_soreno_taupe_2448_reference": ("Installed-layout graphic with grout", "805x805, same format limitations as Ivory. Provides a format-specific appearance reference, not calibrated albedo, relief or a non-repeating face pack."),
    "elm_cortar_clay_square": ("One square swatch", "1701x1701; observed filename identifies CUIT_CLAY_60X60. Physical coverage and identity need confirmation before a 598x1198 body is represented. Do not stretch square marks into a rectangular tile."),
    "elm_cortar_bone_square": ("One square swatch", "1701x1701; observed filename identifies CUIT_BONE_60X60. Same physical-coverage limit as Clay; source filename P45 is not an available-face count."),
    "elm_cortar_bone_additional": ("Installed slab/edge photograph", "1682x1783. Perspective, surrounding wall, trim and lighting are visible. This is a useful edge/finish reference, not an additional clean tile face."),
    "elm_bone_reed_crop": ("Wide relief fragment", "2560x900, approximately 2.844:1 instead of the proposed body's approximately 2.003:1. It shows repeated grooves but no complete tile boundary, certified pitch or depth. Do not stretch it across the whole body or infer millimetre relief from luminance."),
    "elm_cozy_sage_05222": ("One clean rectangular product-face image", "4724x2362, filename 05222_COZY_SAGE_NR_60x120. Source-face resolution is stronger than the small prior swatches; the 05222 versus 05222A identity conflict and complete face set remain unresolved."),
    "elm_cozy_dove_05218": ("One clean rectangular product-face image", "4724x2362, filename 05218_COZY_DOVE_NR_60x120, linked among the Sage page's available colors. It is Dove evidence, not a second Sage face. Resolve 05218 versus 05218A and full-face variation separately."),
    "elm_espresso_swatch": ("One clean rectangular swatch", "600x1200. A single generic family image; exact SKU/calibre linkage and authentic additional faces remain open. Low resolution for close native review is a concern, not a measured render failure."),
    "elm_espresso_additional2": ("Furnished installation photograph", "2146x1397. Multiple floor colors, perspective, grout, chairs, tables and shadows. Not an additional Espresso-only clean face."),
    "elm_espresso_additional1": ("Furnished installation photograph", "1925x1557. Cafe with lit surfaces and furniture occluding floor tiles. Not a clean face or a calibrated material map."),
    "porcelanosa_caliza_100280172": ("Product slab image on gray canvas", "1920x1440 canvas with the tile occupying roughly 1630x810 pixels, including a shadowed edge. Exact 100280172 URL helps identity, but canvas dimensions are not tile-face resolution; full-face pack and physical stack-up remain held."),
}
assert set(NOTES) == {row["id"] for row in capture["assets"]}
for row in capture["assets"]:
    assert hashlib.sha256(Path(row["path"]).read_bytes()).hexdigest() == row["sha256"]

lines = [
    "# Candidate source-image review — preparatory evidence",
    "",
    "2026-11-22 · worker-11 · source capture r01. **All native appearance changes remain held.** This review classifies public source images already inspected; it does not accept a scheme, certify a product application or approve a final material.",
    "",
    "## Result relevant to integration",
    "",
    "All 12 selected official product pages and all 15 selected public images were captured successfully. The original image bytes are preserved in source_candidates/r01/originals; image_capture.json records the exact observed page and image URLs, HTTP result, dimensions, byte count and SHA-256. Each image was visually inspected, including the three images whose first large batch failed by transport. image_metadata_review.json independently reread and matched every captured hash. No map or native appearance was generated.",
    "",
    "The useful new evidence is a separate Sand 24x24 square face, format-specific Soreno 24x48 layout graphics, and high-resolution Cozy Sage/Dove rectangular images. None is a verified complete manufacturer face pack. The additional Bone and Espresso photographs do not increase the usable clean-face count. These distinctions must remain explicit in any producer revision or product-QA disposition.",
    "",
    "No linked ZIP/SBSAR/BLEND/OBJ/MTL face/material archive was observed in the 12 captured product pages. This limited inspection does not establish that the manufacturer has no other public or request-only assets. Do not count responsive image sizes, other colors, rotations, filename suffixes or installed-room photographs as distinct faces of one supplied SKU.",
    "",
    "## Visual disposition",
    "",
    "| Capture ID | Source evidence | Integration limit |",
    "| --- | --- | --- |",
]
for identifier, (kind, note) in NOTES.items():
    lines.append(f"| {identifier} | {kind} | {note} |")
lines.extend([
    "",
    "## Image interpretation and reproducibility",
    "",
    "All 15 files are RGB JPEGs and report EXIF orientation 1. Six contain an ICC profile; profile presence alone does not establish a color-managed capture or calibrated albedo. The receipts distinguish encoded pixel dimensions from the image area occupied by an actual tile. Nominal size names and image aspect ratio do not replace supplied body/calibre dimensions.",
    "",
    "The two Soreno graphics show similar motifs in upper and lower rows. A bounded raw-pixel comparison found nonzero best RGB errors of approximately 11.94 and 12.95 on a 0–255 scale, at vertical offsets of 535 and 536 pixels. That limited probe does not establish pixel-identical faces, a complete distinct-face count or a repeat-free installation. The safe conclusion is unchanged: these are composite layout references with baked joints, not approved clean tile maps.",
    "",
    "Capture chain: scripts/inventory_candidate_assets.py → source_candidates/r01/asset_inventory.json and pages/*.html; scripts/capture_candidate_images.py → image_capture.json and originals/*.jpg; scripts/inspect_candidate_images.py → image_metadata_review.json. Every write is in this worker's folder. Existing receipts are intentionally not overwritten; a future retrieval must use a new revision directory and retain its own script/hash. The repeated-image probe did not save crops or create a new face.",
    "",
    "## Qualified source-lineage lead for material QA",
    "",
    "The ELM Clay and Bone public image filenames contain CUIT and 60X60. The official Livingceramics Cuit page has corresponding color names and Reed/Ribbed product families, and identifies displayed swatches as representative fragments. This is a source-lineage lead, not confirmation that an ELM order code is the same supplied Livingceramics product. Product QA must establish that crosswalk before upstream physical/use data can be applied to an ELM candidate.",
    "",
    "Official lead: https://livingceramics.com/en/productos/cuit-3/ ; official downloads entry: https://livingceramics.com/en/downloads/ . These pages were inspected during research; no request form was submitted. Ask through prime's approved process for full per-face images, exact supplied body/finish/SKU, relief pitch/depth/section and permission for the proposed wet/dry application. Do not invent or synthesize a missing face/profile.",
    "",
    "## Gate consequences",
    "",
    "1. Keep all candidate material applications at HOLD pending exact accepted room/scheme/revision, independent critic Gate 2, candidate-specific QA and prime authorization.",
    "2. Treat clean single-face images as candidate source evidence only. A whole-room non-repeating result still requires an authentic accepted face set and the prescribed visual tests; no rotation, tinting, cloning or upscaling may be represented as additional manufacturer faces.",
    "3. Keep compound host masks, original geometry/UVs, 85 fixture assemblies, 407 fixture references and all camera/lighting locks unchanged. Source acquisition is not authorization to map or save a derivative.",
    "4. Receive the pending external Deep Research result and record each relevant disposition before final signoff. This source review does not substitute for that report.",
    "",
    "## Exact source register",
    "",
    "Each entry retains the page on which the image was actually observed; a color linked from a family/other-color page is not mislabeled as that page's primary color.",
    "",
])
for row in capture["assets"]:
    relative = Path(row["path"]).relative_to(ROOT).as_posix()
    lines.extend([
        f"### {row['id']}", "",
        f"- Observed page: {row['observedOnPage']}",
        f"- Exact image: {row['url']}",
        f"- Local exact bytes: [{Path(row['path']).name}]({relative})",
        f"- Encoded pixels: {row['width']} x {row['height']}; bytes: {row['bytes']}; SHA-256: `{row['sha256']}`.",
        "",
    ])
target = ROOT / "CANDIDATE_ASSET_REVIEW.md"
assert not target.exists()
target.write_text("\n".join(lines), encoding="utf-8")
print(json.dumps({"status": "PREPARATORY_REVIEW_WRITTEN", "assetsInspected": len(NOTES), "path": str(target),
                  "bytes": target.stat().st_size, "mapsGenerated": False, "modelChanged": False}))
