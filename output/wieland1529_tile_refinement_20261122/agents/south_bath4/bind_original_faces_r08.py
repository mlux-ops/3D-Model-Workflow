"""Bind unmodified source images to frozen R08 metadata; no image editing."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime, timezone
from PIL import Image
import json

OWN = Path(__file__).resolve().parent
AGENTS = OWN.parent
SNAP = OWN / "evidence/coordination_r08"

def record(snapshot, key):
    data = json.loads((SNAP / snapshot).read_text(encoding="utf-8"))
    rows = data["records"] if isinstance(data, dict) else data
    matches = [x for x in rows if key in (x.get("name"), x.get("file"))]
    if len(matches) != 1:
        raise ValueError("Expected one source record: " + snapshot + " / " + key)
    return matches[0]

# ID, product, original path, frozen metadata, record key, product URL, limitation.
entries = [
("F01","MSI Cordova Avorio","north_secondary/evidence/msi_cordova_avorio.jpg","north_secondary__reference_receipts.json","msi_cordova_avorio","https://www.msisurfaces.com/porcelain-cordova/avorio/","One square presentation image with tile/edge/canvas. No complete physical face, measured relief, actual work size or multiple-face proof."),
("F02","ELM Cozy Chalk Natural Rectified","north_secondary/evidence/elm_cozy_chalk.jpg","north_secondary__reference_receipts.json","elm_cozy_chalk","https://www.elmsurfaces.com/product/cozy-chalk","One 2:1 source image. 05216/05216A supplied-code crosswalk, actual work size and full face library remain open."),
("F03","ELM Cozy Dove Natural Rectified","north_secondary/evidence/elm_cozy_dove.jpg","north_secondary__reference_receipts.json","elm_cozy_dove","https://www.elmsurfaces.com/product/cozy-dove","One 2:1 source image. Retain its actual cool appearance. No 05218/05218A lot equivalence or complete-library claim."),
("F04","ELM Cozy Sage Natural Rectified","north_secondary/evidence/elm_cozy_sage.jpg","north_secondary__reference_receipts.json","elm_cozy_sage","https://www.elmsurfaces.com/product/cozy-sage","One 2:1 source image. Preserve its real green hue; 05222/05222A identity, actual body and complete face set remain open."),
("F05","Floor & Decor Capri Oyster Matte","north_secondary/evidence/capri_oyster_detail.jpg","north_secondary__reference_receipts.json","capri_oyster_detail","https://www.flooranddecor.com/porcelain-tile/capri-oyster-matte-porcelain-tile-101487718.html","One pale rectangular face on a square white canvas. Do not map the canvas as a tile. Factory, supplied caliber and full face set remain open."),
("F06","ELM Cortar Clay Soft porcelain","north_compact/references/cortar_clay.jpg","north_compact__SOURCE_DOWNLOADS.json","cortar_clay.jpg","https://www.elmsurfaces.com/product/cortar-clay","Original labeled 60x60 supports square/color appearance only. No authentic 598x1198 wall face or Anti-Slip surface; never stretch this to 2:1."),
("F07","ELM Cortar Bone Soft porcelain","north_compact/references/cortar_bone.jpg","north_compact__SOURCE_DOWNLOADS.json","cortar_bone.jpg","https://www.elmsurfaces.com/product/cortar-bone","Square 60x60 color/format reference, not selected rectangular wall face or relief; do not stretch."),
("F08","ELM Cortar Bone Reed Ductile","north_compact/references/cortar_bone_reed.jpg","north_compact__SOURCE_DOWNLOADS.json","cortar_bone_reed.jpg","https://www.elmsurfaces.com/product/bone-reed-cortar","Wide fragment, not a complete tile. Cuit archive corroborates fine concave character only; current order crosswalk, maximum gauge, pitch/depth and full faces remain open."),
("F09","Porcelanosa Bottega Topo 100308549","north_compact/references/bottega_topo_T.jpg","north_compact__TOPO_SOURCES_R04.json","bottega_topo_T.jpg","https://store.porcelanosa.com/us/bottega-topo-47x47","Presentation image includes margin/edge. Not a ready-to-repeat exact-scale face library. Three product photographs do not certify three manufactured faces."),
("F10","ELM / MILEstone Plaster 2.0 Espresso Matte","powder_rooms/references/elm_plaster_espresso.jpg","powder_rooms__REFERENCE_FETCH.json","elm_plaster_espresso.jpg","https://www.elmsurfaces.com/product/espresso","One portrait supplier image. Actual work size, 1102916/1104976 crosswalk and multiple authentic faces remain open."),
("F11","ELM Cortar Terra Soft Textured porcelain","powder_rooms/references/elm_cortar_terra_face.jpg","powder_rooms__NORTH_B_REPLACEMENT_FETCH.json","elm_cortar_terra_face.jpg","https://www.elmsurfaces.com/product/cortar-terra","Original 60x60 square supports color/grain only. Selected 598x1198 wall face remains missing. No stretching or Carved-image recoloring."),
("F12","Porcelanosa Bottega Caliza 100280172","powder_rooms/references/porcelanosa_bottega_caliza_100280172.jpg","powder_rooms__REFERENCE_FETCH.json","porcelanosa_bottega_caliza_100280172.jpg","https://store.porcelanosa.com/us/bottega-caliza-23x47","Exact-code presentation image, not a complete face set. Selected item is 596x1200x11.5 mm; do not transfer another code's 8.5 mm gauge. Concrete effect, not quarried limestone."),
("F13","MILEstone Urban Living Dust Blue Matte / ELM Metra","south_secondary/evidence/milestone-dust-blue-face04.jpg","south_secondary__factory-swatch-receipts.json","milestone-dust-blue-face04.jpg","https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-dust-blue","Factory-named rectangular face04. One face does not close 1104437/1102472 identity, actual work size, lot or non-repeating-library evidence."),
("F14","MILEstone Urban Living Sand Matte wall / ELM Metra","south_secondary/evidence/milestone-sand-face03.jpg","south_secondary__factory-swatch-receipts.json","milestone-sand-face03.jpg","https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-sand","Factory-named rectangular face03 for 1104433. This is one selected-format source, not full library, supplied caliber or assembly proof."),
("F15","MILEstone Urban Living Jasper Matte / ELM Metra","south_secondary/evidence/milestone-jasper-face04.jpg","south_secondary__factory-swatch-receipts.json","milestone-jasper-face04.jpg","https://www.milestonetiles.com/products/urban-living-24x48-matte-porcelain-tile-in-jasper","Factory-named rectangular face04; current factory code 1104434. Dealer/lot, full set, physical undertone beside retained stone and wet assembly remain open."),
("F16","MILEstone Urban Living Sand Matte level floor","south_secondary/evidence/milestone-sand-24x24-face09.jpg","south_secondary__factory-swatch-receipts.json","milestone-sand-24x24-face09.jpg","https://www.milestonetiles.com/products/urban-living-24x24-matte-porcelain-tile-in-sand","Factory-named square face09 for 1104859 closes a format-image gap only; no floor, falls, pan, waterproofing, lot or complete-set acceptance."),
("F17","ELM Cortar Bone Ribbed Ductile","south_bath4/evidence/bone_ribbed_reference.jpg",None,None,"https://www.elmsurfaces.com/product/bone-ribbed-cortar","Wide crop matches baseline packed bitmap hash. It gives no full outline, measured convex profile or exact wet-use approval. Cuit archive is not a current purchase-code crosswalk."),
("F18","ELM Cortar Charcoal Soft porcelain","south_bath4/evidence/charcoal_swatch.jpg","coordinator__swatch_sources.json","charcoal_swatch.jpg","https://www.elmsurfaces.com/product/cortar-charcoal","Small responsive 60x60 color reference. It does not authenticate selected 298x598 Soft/Anti-Slip surfaces, full face set or pan suitability."),
]
faces = []
for identity, product, relative, metadata, key, product_url, limitation in entries:
    path = AGENTS / relative
    data = path.read_bytes()
    digest = sha256(data).hexdigest()
    with Image.open(path) as im:
        pixels = list(im.size)
        im.verify()
    if metadata:
        source = record(metadata, key)
        url = source.get("url") or source.get("source_url")
        expected = source.get("sha256")
        if expected and digest != expected:
            raise ValueError("Image hash differs from frozen receipt: " + identity)
        if source.get("bytes") and len(data) != source["bytes"]:
            raise ValueError("Image byte count differs from frozen receipt: " + identity)
    else:
        url = "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/665f5a267300f4d7d54139e3_Cortar%20Bone%20Ribbed.jpg"
        expected = "1ffb8ffa7f7c1ff0fee7e4570f255d7a53880caf7cd165c7e4490f30e819ce60"
        if digest != expected:
            raise ValueError("Bone Ribbed original differs from recorded packed-source hash")
    if not url:
        raise ValueError("No exact source URL: " + identity)
    faces.append({"face_id":identity,"product":product,"original_path_from_agents":relative,"source_url":url,"product_url":product_url,"bytes":len(data),"sha256":digest,"pixels":pixels,"frozen_metadata":metadata,"prior_hash_available":bool(expected),"limitation":limitation,"native_map_accepted":False})
manifest = {"checked_utc":datetime.now(timezone.utc).isoformat(),"scope":"Original appearance-reference identity only; no image modification or product/native acceptance","faces":faces}
(SNAP / "FACE_IDENTITY.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
lines = [
"# Original appearance references — R08","",
"**22 November 2026 | source identity evidence only; no complete native map or face library accepted**","",
"The 18 records bind unmodified original bytes to source URLs and exact candidate IDs in [CANDIDATE_IDENTITY_R08](CANDIDATE_IDENTITY_R08.md). Original image hashes, byte counts and decoding were checked against frozen receipts where a prior hash exists. No image is stretched, recolored, regenerated or edited here. Prior visual observations are recorded in [VISUAL_REVIEW_NOTES](VISUAL_REVIEW_NOTES.md) and [SOURCE_IMAGE_ADDENDUM_R04](SOURCE_IMAGE_ADDENDUM_R04.md); this integrity check does not create a new design verdict.","",
"The frozen [independent source review R04](evidence/coordination_r07/luxury_critic__SOURCE_EVIDENCE_REVIEW_R04.md) separately evaluates the official Cuit fragments. Their qualitative Reed/Ribbed distinction and dry bedroom setting do not establish current Cortar purchase identity, full selected tile faces or wet-use approval.","",
]
for face in faces:
    relative = "../" + face["original_path_from_agents"]
    if face["original_path_from_agents"].startswith("south_bath4/"):
        relative = face["original_path_from_agents"].removeprefix("south_bath4/")
    lines += [
    "## " + face["face_id"] + " — " + face["product"],"",
    "- Product page: [exact product link](" + face["product_url"] + ").",
    "- Source: [original published image](" + face["source_url"] + "); [preserved local original](" + relative + ").",
    "- Original: " + str(face["pixels"][0]) + " × " + str(face["pixels"][1]) + " pixels; " + str(face["bytes"]) + " bytes; SHA256 " + chr(96) + face["sha256"] + chr(96) + ".",
    "- Limits: " + face["limitation"],"",
    ]
lines += [
"## Release boundary","",
"A supplier image can identify a color without establishing a supplied revision, measured geometry, exact use, caliber or full variation set. Face03/04/09 names identify those files, not the complete manufactured range. One repeated image, square-to-rectangle stretching, artificial grain or luminance-derived relief does not close the visual fidelity gate.","",
"Machine-readable receipts: [FACE_IDENTITY.json](evidence/coordination_r08/FACE_IDENTITY.json). No new native or schedule authorization follows from this register.","",
]
(OWN / "FACE_IDENTITY_R08.md").write_text("\n".join(lines),encoding="utf-8")
print(json.dumps({"original_images_checked":len(faces),"prior_hashes_available":sum(x["prior_hash_available"] for x in faces),"accepted_native_maps":0,"outputs":["FACE_IDENTITY_R08.md","evidence/coordination_r08/FACE_IDENTITY.json"]},indent=2))

