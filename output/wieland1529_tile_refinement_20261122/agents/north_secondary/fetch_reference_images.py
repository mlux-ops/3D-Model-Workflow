"""Fetch a finite set of cited public design-reference images for visual review."""
from pathlib import Path
import hashlib
import json
import urllib.request
from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "evidence"
OUT.mkdir(exist_ok=True)
REFERENCES = {
    "elm_cozy_chalk": "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/65ba762f6e3aff1228086a1b_05216_COZY_CHALK_NR_60x120.jpg",
    "capri_oyster_product": "https://i8.amplience.net/i/flooranddecor/101487718_capri-oyster-matte-porcelain-tile_display?fmt=auto&qlt=85",
    "capri_oyster_detail": "https://i8.amplience.net/i/flooranddecor/101487718_2?fmt=auto&qlt=85",
    "nki_guest_vanity": "https://static.wixstatic.com/media/901240_d49d46008b9a4b17a1ca4bbdd91ecada~mv2.jpg",
    "nki_guest_shower": "https://static.wixstatic.com/media/901240_f1af0cb59b50483e8e6caae3179d0fe6~mv2.png",
    "magnolia_bath_2": "https://images.squarespace-cdn.com/content/v1/634efb809fd81d187fb6e9fa/1790117253203-P323LXFHGCO4HUCIGT8J/b_Magnolia_Bath_2.jpg",
    "magnolia_bath_4": "https://images.squarespace-cdn.com/content/v1/634efb809fd81d187fb6e9fa/1790117169182-MYYAK0P76AF1SMXN05EG/d_Magnolia_Bath_4%25281%2529.jpg",
    "archipelago_bath_44": "https://images.adsttc.com/media/images/5fbc/f1af/63c0/17d6/2c00/0982/large_jpg/NORM_ARCHITECTS_ARCHIPELAGO_HOUSE_44.jpg?1606218116",
    "sandbjerg_43": "https://normcph.com/wp-content/uploads/2024/02/Sandbjerg_Residence_43_low-1.jpg",
    "life_house_16b": "https://www.johnpawson.com/assets/Works/2016-Life-House/Life_House_16b.jpg",
    "life_house_17": "https://www.johnpawson.com/assets/Works/2016-Life-House/Life_House_17.jpg",
    "life_house_18": "https://www.johnpawson.com/assets/Works/2016-Life-House/Life_House_18.jpg",
    "elm_cozy_sage": "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/65ba7457ee7ce56a61bb1a1f_05222_COZY_SAGE_NR_60x120.jpg",
    "elm_cozy_dove": "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/65ba797d2bd87ed869f36451_05218_COZY_DOVE_NR_60x120.jpg",
    "archipelago_56": "https://normcph.com/wp-content/uploads/2023/10/NORM_ARCHITECTS_ARCHIPELAGO_HOUSE_lowres_56.jpg",
    "archipelago_66": "https://normcph.com/wp-content/uploads/2023/10/NORM_ARCHITECTS_ARCHIPELAGO_HOUSE_lowres_66.jpg",
    "sandbjerg_50": "https://normcph.com/wp-content/uploads/2024/02/Sandbjerg_Residence_50_low-1.jpg",
    "sandbjerg_53": "https://normcph.com/wp-content/uploads/2024/02/Sandbjerg_Residence_53_low-1.jpg",
    "life_house_13": "https://www.johnpawson.com/assets/Works/2016-Life-House/Life_House_13.jpg",
    "life_house_14b": "https://www.johnpawson.com/assets/Works/2016-Life-House/Life_House_14b.jpg",
    "life_house_15": "https://www.johnpawson.com/assets/Works/2016-Life-House/Life_House_15.jpg",
    "msi_soreno_ivory": "https://cdn.msisurfaces.com/images/porcelainceramic/soreno-ivory-porcelain.jpg",
    "msi_cordova_avorio": "https://cdn.msisurfaces.com/images/porcelainceramic/cordova-avorio-porcelain.jpg",
    "elm_cozy_cotto": "https://cdn.prod.website-files.com/6508c8490fee3dfe75080d5e/67a925eec1331b7cfdb006ec_65b97ec7dbefb6092bb43445_05221_COZY_COTTO_NR_60x120%20(2).jpg",
}

records = []
for name, url in REFERENCES.items():
    target = OUT / (name + ".jpg")
    try:
        if not target.exists():
            request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(request, timeout=25) as response:
                data = response.read()
            with target.open("xb") as handle:
                handle.write(data)
        data = target.read_bytes()
        with Image.open(target) as source:
            size = list(source.size)
            preview = source.convert("RGB")
            preview.thumbnail((800, 800))
            preview_path = OUT / (name + "_review.jpg")
            preview.save(preview_path, quality=92)
        record = {"name": name, "url": url, "date": "2026-11-22", "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "original_size": size, "original": str(target), "review": str(preview_path), "status": "fetched; visual interpretation pending"}
    except Exception as error:
        record = {"name": name, "url": url, "date": "2026-11-22", "error": str(error), "status": "unresolved"}
    records.append(record)
    print(json.dumps({key: value for key, value in record.items() if key in ("name", "status", "error")}))
(OUT / "reference_receipts.json").write_text(json.dumps(records, indent=2), encoding="utf-8")

