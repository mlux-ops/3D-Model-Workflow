"""Print bounded observed product-asset groups from captured official pages."""
from pathlib import Path
from urllib.parse import urlsplit
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
receipt = json.loads((ROOT / "source_candidates/r01/asset_inventory.json").read_text(encoding="utf-8"))
selected = set(sys.argv[1:])


def products(value):
    result = []
    if isinstance(value, dict):
        if value.get("@type") == "Product":
            result.append({key: value.get(key) for key in ("name", "sku", "image", "url")})
        for child in value.values():
            result.extend(products(child))
    elif isinstance(value, list):
        for child in value:
            result.extend(products(child))
    return result


for page in receipt["pages"]:
    if selected and page["id"] not in selected:
        continue
    grouped = {}
    for asset in page.get("productNamedCandidates", []):
        path = urlsplit(asset["url"]).path
        key = re.sub(r"-p-\d+(?=\.[^.]+$)", "", path)
        if key not in grouped:
            grouped[key] = {"pathGroup": key, "observedUrls": [], "labels": [], "tags": []}
        group = grouped[key]
        group["observedUrls"].append(asset["url"])
        if asset["label"] and asset["label"] not in group["labels"]:
            group["labels"].append(asset["label"])
        if asset["tag"] not in group["tags"]:
            group["tags"].append(asset["tag"])
    groups = []
    for group in grouped.values():
        urls = group.pop("observedUrls")
        preferred = next((url for url in urls if not re.search(r"-p-\d+(?=\.[^.]+$)", urlsplit(url).path) and "width=" not in url), urls[0])
        group.update({"observedRepresentativeUrl": preferred, "urlVariantCount": len(urls)})
        groups.append(group)
    print(json.dumps({"id": page["id"], "status": page["status"], "pageUrl": page["pageUrl"],
                      "productStructuredData": products(page.get("structuredProductData", [])),
                      "candidateGroups": groups}, ensure_ascii=False))
