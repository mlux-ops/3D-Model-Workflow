"""Compare exact model data between two native SketchUp mesh exports."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path


def canonical_hash(folder, name):
    path = folder / name
    with gzip.open(path, "rt", encoding="utf-8") if path.suffix == ".gz" else path.open(encoding="utf-8") as handle:
        obj = json.load(handle)
    obj.pop("metadata", None)
    canonical = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def texture_hashes(folder):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (folder / "materials").glob("*.png")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    documents = {name: tuple(canonical_hash(folder, name) for folder in (args.reference, args.candidate))
                 for name in ("geometry.json.gz", "occurrences.json", "materials/materials.json")}
    reference, candidate = (texture_hashes(p) for p in (args.reference, args.candidate))
    passed = all(a == b for a, b in documents.values()) and reference == candidate
    print(json.dumps({"identical": passed, "document_sha256_reference_candidate": documents,
                      "reference_png_count": len(reference), "candidate_png_count": len(candidate),
                      "all_png_filenames_and_bytes_equal": reference == candidate}, indent=2))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
