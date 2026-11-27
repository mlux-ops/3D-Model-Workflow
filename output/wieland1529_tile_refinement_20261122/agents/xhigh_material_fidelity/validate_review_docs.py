"""Validate the worker-19 review documents and their local evidence pointers."""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


HERE = Path(__file__).resolve().parent
DOCS = [
    "MATERIAL_FACE_AUTHENTICITY_REGISTER.md",
    "RENDER_VISUAL_VETO_CHECKLIST.md",
    "DIAGNOSTIC_SOURCE_CONTRACT.md",
    "ADDITIONAL_FACTORY_FACE_SEARCH.md",
    "DIAG01_SIGNED_V2_SOURCE_AND_FIDELITY_VERDICT.md",
    "R05_AUTHENTIC_FACE_GAP_AND_SOURCE_REQUESTS.md",
]
ROOM_TOKENS = [
    "N Primary",
    "N Bath 2",
    "N Bath 3",
    "N Bath 4",
    "N Main Powder",
    "N Lower Powder",
    "S Primary",
    "S Bath 2",
    "S Bath 3",
    "S Bath 4",
    "S Powder",
]


def main() -> None:
    records = []
    failures = []
    source_receipt = json.loads((HERE / "SOURCE_AND_GALLERY_READBACK.json").read_text(encoding="utf-8"))
    face_document = (HERE / DOCS[0]).read_text(encoding="utf-8")
    source_attestation = []
    for source in source_receipt["assets"]:
        present = source["sha256"] in face_document and source["sourceUrl"] in face_document
        source_attestation.append({"id": source["id"], "hashAndUrlRepresented": present})
        if not present:
            failures.append({"missingOriginalSourceCitation": source["id"]})
    for name in DOCS:
        path = HERE / name
        raw = path.read_bytes()
        source = raw.decode("utf-8")
        local_links = []
        for target in re.findall(r"\]\(([^)\n]+)\)", source):
            # URLs and same-file heading anchors cannot be validated as local files.
            if "://" in target or target.startswith("#"):
                continue
            href = target.split("#", 1)[0].split("?", 1)[0]
            local_path = (HERE / href).resolve()
            passed = local_path.exists()
            local_links.append({"target": target, "exists": passed})
            if not passed:
                failures.append({"document": name, "broken_link": target})
        record = {
            "document": name,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "sizeBytes": len(raw),
            "lineCount": len(source.splitlines()),
            "localLinkCount": len(local_links),
            "localLinksValid": sum(item["exists"] for item in local_links),
            "localLinks": local_links,
        }
        if name.startswith("MATERIAL_"):
            record["roomsNamed"] = [room for room in ROOM_TOKENS if room.lower() in source.lower()]
            if len(record["roomsNamed"]) != len(ROOM_TOKENS):
                failures.append({"document": name, "missingRooms": sorted(set(ROOM_TOKENS) - set(record["roomsNamed"]))})
        elif name.startswith("RENDER_"):
            record["vetoIdsNamed"] = sorted(set(re.findall(r"V(?:0[1-9]|1[0-2])", source)))
            record["testIdsNamed"] = sorted(set(re.findall(r"F(?:0[1-9]|1[0-2])", source)))
            if len(record["vetoIdsNamed"]) != 12 or len(record["testIdsNamed"]) != 12:
                failures.append({"document": name, "incompleteGateIds": True})
        elif name.startswith("DIAGNOSTIC_"):
            required = [
                "N3-R04-A",
                "N3-R04-B",
                "DIAGNOSTIC_COLOR_ROI_EVIDENCE.json",
                "N4-B",
                "S3-B",
                "Tones Emerald",
                "Capri Oyster",
                "SOURCE-DERIVED",
                "COLOR-CONTRAST USEFUL",
                "MISLEADING",
                "NO FINAL IMAGE PASS",
                "same-camera",
                "grout",
                "face",
                "wet",
                ">93",
            ]
            missing_terms = [term for term in required if term.lower() not in source.lower()]
            record["diagnosticRequiredTerms"] = len(required)
            record["diagnosticMissingTerms"] = missing_terms
            if missing_terms:
                failures.append({"document": name, "missingDiagnosticTerms": missing_terms})
        elif name.startswith("ADDITIONAL_"):
            needed = ["Cozy", "Piemme", "05222A", "05222", "Capri", "101487718", "Sand", "Jasper", "429", "CODE ALIAS UNPROVEN", "factory_face_evidence", "OEM"]
            missing = [term for term in needed if term.lower() not in source.lower()]
            record["factorySearchMissingTerms"] = missing
            if missing:
                failures.append({"document": name, "factorySearchMissingTerms": missing})
        elif name.startswith("DIAG01_SIGNED_"):
            needed = ["d7dd360a13dd8cd4e200707d4656fb20c72f1114d95f2e16c79e47b7b715b636",
                      "#EAE7E4", "#EAE5E2", "4666da0200284c16a8ebc7f3611c0c9438cf6f6ac8e20f1bdbc7f1602021c8be",
                      "NO", "YES", "INCONCLUSIVE", "NONRELEASE", "six", "read-only"]
            missing = [term for term in needed if term.lower() not in source.lower()]
            record["signedVerdictMissingTerms"] = missing
            if missing:
                failures.append({"document": name, "signedVerdictMissingTerms": missing})
        elif name.startswith("R05_"):
            needed = ["1104974", "1104433", "1104434", "1102914", "1102468", "1102469",
                      "563a389f", "0338a5cd", "4829012e", "HOLD", "face", "lot"]
            missing = [term for term in needed if term.lower() not in source.lower()]
            record["r05RequiredTermsMissing"] = missing
            if missing:
                failures.append({"document": name, "r05RequiredTermsMissing": missing})
        records.append(record)
    receipt = {
        "reviewerScope": "source and document validation only",
        "documents": records,
        "sourceImageCitations": source_attestation,
        "sourceCitationCountVerified": sum(entry["hashAndUrlRepresented"] for entry in source_attestation),
        "failures": failures,
    }
    (HERE / "DOCUMENT_VALIDATION.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "documents": [
                    {
                        "name": item["document"],
                        "sha256": item["sha256"],
                        "lines": item["lineCount"],
                        "localLinks": item["localLinkCount"],
                        "validLinks": item["localLinksValid"],
                    }
                    for item in records
                ],
                "sourceImagesVerified": receipt["sourceCitationCountVerified"],
                "failures": failures,
            },
            indent=2,
        )
    )
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
