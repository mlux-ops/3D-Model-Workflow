#!/usr/bin/env python3
"""Regenerate the current xhigh author's 18-scheme independent Gate 2 scorecard.

Checks the exact three revised author briefs against SHA256 then freezes the
independent H/C/A/L/P/I/T/D vectors in this script. It deliberately leaves
the earlier original-author 18-scheme scorecard unchanged.
"""

import csv
import hashlib
import json
import sys
from decimal import Decimal
from pathlib import Path


HERE = Path(__file__).resolve().parent
AGENTS = HERE.parent
WEIGHTS = {
    "H": Decimal("0.20"), "C": Decimal("0.15"), "A": Decimal("0.15"),
    "L": Decimal("0.15"), "P": Decimal("0.10"), "I": Decimal("0.10"),
    "T": Decimal("0.10"), "D": Decimal("0.05"),
}
CRITERIA = tuple(WEIGHTS)
SOURCES = {
    "North secondary R04": (
        "xhigh_north_secondary/REVISED_SCHEMES.md",
        "1bd9daa95857149fa42f3fb8cb0e734c8080bed5d15a1214fba4b9f3dfda2b48",
        ("N2-A", "N2-B", "N3-A", "N3-B"),
    ),
    "North compact/powder xhigh": (
        "xhigh_north_compact_powder/REVISED_SCHEMES.md",
        "ff357407cc149ddf115478887dd73faa03b1535f0c1a14e6e73274927022773d",
        ("N4-A", "N4-B", "N-PW-A", "N-PW-B", "N-LPW-A", "N-LPW-B"),
    ),
    "South house xhigh": (
        "xhigh_south_house/REVISED_SCHEMES.md",
        "a2649c205ab6160de56ab19182c99571bcd71d20ecf8d89ba4e9162cf8cd5e1a",
        ("S2-A", "S2-B", "S3-A", "S3-B", "S4-A", "S4-B", "S-PW-A", "S-PW-B"),
    ),
}
REVISED_NORTH = {
    "N2-A": {
        "id": "N2-R04-A",
        "identity": "Cordova Avorio BACK+actual NICHE ONLY; Cozy Chalk entire continuous controls+vanity AND low wet return/cap; retained Clay level floor",
        "scores": (8.5, 8.5, 6.5, 6.5, 7.5, 7, 5, 8.5),
        "why": "Real 457.2mm recess framed by Chalk but Cordova source/Chalk codes and 74.8mm Ecostat above existing cap unresolved",
    },
    "N2-B": {
        "id": "N2-R04-B",
        "identity": "FLAT Cortar Clay Soft entire original wet, niche, low return/cap, and controls/vanity; distinct retained smaller-body Clay level floor; NO Cozy Dove",
        "scores": (8.5, 8, 6.5, 6.5, 8, 6.5, 5.5, 7),
        "why": "New all-Clay volume risks monolithic tan box; selected-size source-face set unavailable, existing cap/support and tub conflict unresolved",
    },
    "N3-A": {
        "id": "N3-R04-A",
        "identity": "Cozy Sage on six original wet shower liner polygons ONLY; original White Dove DRY vanity/rail paint, Cortar Grey room floor and existing BNX point pan retained",
        "scores": (8, 8.5, 7.5, 7, 8.5, 6.5, 6, 8.5),
        "why": "Physically sounder wet-only scope but green shower portal may remain isolated from White Dove dry room; exact Sage code/face set, wet fittings/pan unresolved",
    },
    "N3-B": {
        "id": "N3-R04-B",
        "identity": "Capri Oyster 101487718 on identical six original wet liners ONLY; original White Dove DRY vanity, Cortar Grey room floor and BNX point pan retained",
        "scores": (7.5, 8, 7.5, 7, 7.5, 6.5, 6, 6.5),
        "why": "Source body and five-course study better documented, but overly pale wet versus White Dove/white basin; full face set and original pan assembly held",
    },
}
REVIEW_FILES = {
    "North secondary R04": "R04_NORTH_SECONDARY_INDEPENDENT_REVIEW.md",
    "North compact/powder xhigh": "R04_NORTH_COMPACT_POWDER_INDEPENDENT_REVIEW.md",
    "South house xhigh": "R04_SOUTH_HOUSE_INDEPENDENT_REVIEW.md",
}


def main():
    input_receipts = []
    for label, (path, expected, ids) in SOURCES.items():
        full = AGENTS / path
        found = hashlib.sha256(full.read_bytes()).hexdigest()
        if found != expected:
            raise RuntimeError(
                f"Source revision changed: {label}: expected {expected}, actual {found}. "
                "Independently re-review new scheme and amend this script."
            )
        input_receipts.append((label, path, found, len(ids)))

    previous = json.loads((HERE / "SCORECARD_SOURCE.json").read_text(encoding="utf-8"))
    previous_by_id = {row["id"]: row for row in previous["schemes"]}
    ids = [i for _name, (_file, _sha, keys) in SOURCES.items() for i in keys]
    assert len(ids) == 18 and len(set(ids)) == 18
    assert set(ids) == set(previous_by_id)

    rows = []
    for label, (_path, hash_, keys) in SOURCES.items():
        for key in keys:
            old = previous_by_id[key]
            revision = REVISED_NORTH.get(key)
            values = revision["scores"] if revision else tuple(old["scores"][criterion] for criterion in CRITERIA)
            if len(values) != 8 or any(not 1 <= float(n) <= 10 for n in values):
                raise ValueError(f"Bad rubric values: {key}")
            weighted = sum(Decimal(str(v)) * WEIGHTS[c] for c, v in zip(CRITERIA, values))
            doc_id = revision["id"] if revision else key
            rows.append({
                "id": doc_id, "room": old["room"], "author_revision": label,
                "author_sha256": hash_,
                "actual_scheme_identity": revision["identity"] if revision else old["identity"],
                **{k: str(v) for k, v in zip(CRITERIA, values)},
                "weighted": format(weighted, ".3f"),
                "lowest": str(min(values)),
                "status": "REVISE",
                "source_stage": "written revision and baseline photographs; no native after-render",
                "specific_hold": revision["why"] if revision else old["gate_reason"],
                "critic_report": REVIEW_FILES[label],
            })
    assert len(rows) == 18
    assert all(Decimal(row["weighted"]) < Decimal("8.5") for row in rows)

    out_csv = HERE / "CURRENT_XHIGH_18_SCHEME_SCORECARD.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    lines = [
        "# Current Extra High exact A/B Gate 2 scorecard — 1529 N Wieland",
        "",
        "**22 November 2026 | independent worker-13 | 18 REVISE / 0 PASS; source SHA256 frozen**",
        "",
        "This supersedes the former 18-option **author-version** scores for the current "
        "xhigh revision stage, but does not alter any earlier historical review. "
        "It is **document-stage** criticism with original r01 photographs and true "
        "product references, not a native after-render or product/construction approval.",
        "",
        "Rubric: **H20** material hierarchy; **C15** architectural coherence; "
        "**A15** material authenticity; **L15** actual layout/joint/niche/edges; "
        "**P10** stone/wood/metal palette; **I10** light/ambience; **T10** technical "
        "suitability/maintenance/buildability; **D5** lasting distinction. "
        "Weighted target >=8.5, no criterion <7 and no construction HOLD. "
        "Independent Gate3/4/5 decisions required separately.",
        "",
        "| Actual scheme | Room | H | C | A | L | P | I | T | D | Weighted | Gate2 |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for r in rows:
        lines.append(
            "| " + " | ".join(
                [r["id"], r["room"], *[r[k] for k in CRITERIA],
                 f'**{r["weighted"]}**', r["status"]]
            ) + " |"
        )
    lines += [
        "",
        "## Actual unchanged versus changed identities",
        "",
        "North Bath2 **R04-B is now flat Clay throughout**, replacing the earlier "
        "Dove B; North Bath2 R04-A has **Chalk on the low wall/cap**, not Cordova. "
        "North Bath3 R04 A/B both **retain dry White Dove paint** and tile only "
        "six existing wet liner polygons; these scope changes require a fresh exact "
        "technical review. The other fourteen author options are materially the "
        "same as prior but have new exact design-control briefs. **S4-A flat Clay** "
        "and **S4-B wet Bone Ribbed** are not interchangeable. B-flat remains "
        "a separately unscored proposed alternate.",
        "",
        "## Document provenance, exact SHA256",
        "",
        "| Current author | Source document | Exact SHA256 | Candidate count |",
        "| --- | --- | --- | ---: |",
    ]
    for label, path, hash_, n in input_receipts:
        lines.append(f"| {label} | `../{path}` | `{hash_}` | {n} |")
    lines += [
        "",
        "## Per-scheme controlling questions",
        "",
        "| Scheme | Exact identity | Open concern |",
        "| --- | --- | --- |",
    ]
    for r in rows:
        lines.append(
            "| " + " | ".join(
                [r["id"], r["actual_scheme_identity"], r["specific_hold"]]
            ).replace("\n", " ") + " |"
        )
    lines += [
        "",
        "Review by author: [North secondary R04](R04_NORTH_SECONDARY_INDEPENDENT_REVIEW.md), "
        "[North Bath4/powders](R04_NORTH_COMPACT_POWDER_INDEPENDENT_REVIEW.md), "
        "[South whole house](R04_SOUTH_HOUSE_INDEPENDENT_REVIEW.md). "
        "Deep Research disposition: [review](RESEARCH_SOURCE_DISPOSITION.md). "
        "The separate independent [xhigh Gate3 ledger](../xhigh_material_qa/GATE3_CURRENT_SCHEME_REGISTER.md) "
        "reviewed old author scopes and must be amended when the R04 material extents change. "
        "Independent [material-face evidence](../xhigh_material_fidelity/MATERIAL_FACE_AUTHENTICITY_REGISTER.md) "
        "currently identifies **no complete genuine manufacturer multi-face packs**.",
        "",
        "**Reproduction:** Run `python "
        "output/wieland1529_tile_refinement_20261122/agents/"
        "xhigh_luxury_critic/recalculate_current_xhigh_scorecard.py` from repository root. "
        "The script fails if any of the three author briefs has changed SHA256 "
        "since this specific independent review. See generated CSV for precise "
        "full criteria/actual material identities.",
        "",
    ]
    (HERE / "CURRENT_XHIGH_18_SCHEME_SCORECARD.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )
    top = sorted(rows, key=lambda r: Decimal(r["weighted"]), reverse=True)[:5]
    print("Verified all three exact author source SHA256 values")
    print("Scored and generated 18/18 actual current xhigh A/B choices: 18 REVISE, 0 PASS")
    print("Top:", "; ".join(f'{r["id"]}={r["weighted"]}' for r in top))
    print("Saved:", out_csv.name, "CURRENT_XHIGH_18_SCHEME_SCORECARD.md")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, ValueError, KeyError, RuntimeError, OSError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(2)
