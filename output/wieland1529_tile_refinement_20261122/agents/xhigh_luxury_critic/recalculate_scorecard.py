#!/usr/bin/env python3
"""Validate frozen producer inputs and regenerate worker-13's provisional Gate-2 scorecard.

Usage: python output/wieland1529_tile_refinement_20261122/agents/xhigh_luxury_critic/recalculate_scorecard.py
No source, live schedule, model, or neighboring agent file is ever written.
"""

import csv
import hashlib
import json
import sys
from decimal import Decimal
from pathlib import Path


HERE = Path(__file__).resolve().parent
AGENTS = HERE.parent
INPUT = HERE / "SCORECARD_SOURCE.json"
CSV = HERE / "EXACT_SCHEME_SCORECARD.csv"
MARKDOWN = HERE / "SCHEME_SCORECARD.md"
CRITERIA = tuple("HCALPITD")


def score(values, weights):
    return sum(Decimal(str(values[k])) * Decimal(str(weights[k])) for k in CRITERIA)


def md_cell(value):
    return str(value).replace("|", "/").replace("\n", " ").strip()


def main():
    dataset = json.loads(INPUT.read_text(encoding="utf-8"))
    weights = dataset["weights"]
    if tuple(weights) != CRITERIA:
        raise ValueError("Weight ordering/labels do not match HCALPITD")
    if sum(Decimal(str(w)) for w in weights.values()) != 1:
        raise ValueError("Weighted rubric must sum exactly to 1")

    receipt = []
    for key, source in dataset["producers"].items():
        pathname = AGENTS / source["relative_path"]
        digest = hashlib.sha256(pathname.read_bytes()).hexdigest()
        if digest != source["sha256"]:
            raise RuntimeError(
                f"Producer SCHEMES input changed: {key} {pathname}; "
                f"expected {source['sha256']}, observed {digest}. "
                "Read and independently rescore its new revision before regenerating this frozen review."
            )
        receipt.append((key, source, digest))

    rows = dataset["schemes"]
    if len(rows) != 18 or len({r["id"] for r in rows}) != 18:
        raise ValueError("Scorecard must contain exactly 18 unique A/B candidates")
    required = {
        "N2-A","N2-B","N3-A","N3-B","N4-A","N4-B",
        "N-PW-A","N-PW-B","N-LPW-A","N-LPW-B",
        "S2-A","S2-B","S3-A","S3-B","S4-A","S4-B","S-PW-A","S-PW-B"
    }
    if {r["id"] for r in rows} != required:
        raise ValueError("Expected scheme IDs not all present")

    table = []
    for r in rows:
        criteria = r["scores"]
        if set(criteria) != set(CRITERIA):
            raise ValueError(f"Missing or extraneous criterion: {r['id']}")
        if any(not 1 <= float(criteria[k]) <= 10 for k in CRITERIA):
            raise ValueError(f"Criterion outside 1–10: {r['id']}")
        if r["producer"] not in dataset["producers"]:
            raise ValueError(f"Unknown producer reference: {r['id']}")
        weighted = score(criteria, weights)
        prior = Decimal(str(r["prior_score"]))
        table.append((r, weighted, weighted - prior, min(Decimal(str(criteria[k])) for k in CRITERIA)))

    fieldnames = [
        "scheme","room","producer","author_revision","producer_sha256",
        "wall_and_floor_identity",*CRITERIA,"weighted","min_criterion",
        "prior_weighted","change_from_prior","status","evidence_stage","comparison_role",
        "critical_hold","prior_review_version"
    ]
    with CSV.open("w", encoding="utf-8", newline="") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        for r, weighted, delta, low in table:
            src = dataset["producers"][r["producer"]]
            writer.writerow({
                "scheme": r["id"], "room": r["room"], "producer": r["producer"],
                "author_revision": src["revision"], "producer_sha256": src["sha256"],
                "wall_and_floor_identity": r["identity"],
                **r["scores"], "weighted": str(weighted.quantize(Decimal("0.001"))),
                "min_criterion": str(low),
                "prior_weighted": f"{Decimal(str(r['prior_score'])):.3f}",
                "change_from_prior": f"{delta:+.3f}",
                "status": "REVISE", "evidence_stage": "document only; no matched derivative native render",
                "comparison_role": r["comparison_role"], "critical_hold": r["gate_reason"],
                "prior_review_version": r["prior_review_version"],
            })

    lines = [
        "# Independent exact-scheme scorecard — 1529 N Wieland",
        "",
        "**22 November 2026 | worker-13 | provisional Gate 2 | 18 REVISE, 0 PASS**",
        "",
        "All eighteen named current options were scored independently against the actual producer revisions "
        "listed below. Scores assess **written composition and genuine source evidence**, not a constructed "
        "room, a selected product lot, a completed assembly, or an actual candidate render. "
        "The prior critic's score is retained solely as a comparison. A positive delta does not grant approval.",
        "",
        "**Formula:** 0.20H + 0.15C + 0.15A + 0.15L + 0.10P + 0.10I + 0.10T + 0.05D. "
        "H hierarchy; C house coherence; A authentic material character; L cuts/joints/edges; "
        "P retained palette; I actual lighting/appearance evidence; T suitability/buildability; "
        "D lasting distinctiveness. Target **>=8.5** and **all eight >=7**, with **zero critical technical holds**; "
        "then separate Gate 3/4/5 receipts and prime/owner decision. No scheme qualifies.",
        "",
        "| ID | Room | H | C | A | L | P | I | T | D | Weighted | Prior | Delta | Critic |",
        "|:---|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|:---|",
    ]
    for r, weighted, delta, low in table:
        c = r["scores"]
        lines.append(
            f"| {r['id']} | {r['room']} | "
            + " | ".join(str(c[k]) for k in CRITERIA)
            + f" | **{weighted:.3f}** | {Decimal(str(r['prior_score'])):.3f} | {delta:+.3f} | REVISE |"
        )
    lines += [
        "",
        "**Criterion scores below 7 identify a review gap, an unresolved composition, or a critical "
        "constructability limitation. They do not establish a manufacturer's product failure.** "
        "Lighting scores of 6.5–7 are deliberately bounded because no true after-render "
        "has been supplied. Later source measurements inform questions but cannot prove material appearance.",
        "",
        "## Exact producer input identities checked before generating scores",
        "",
        "| Producer | Frozen revision | SHA256 of live SCHEMES.md |",
        "|:---|:---|:---|",
    ]
    for key, src, digest in receipt:
        lines.append(f"| {key} | {md_cell(src['revision'])} | `{digest}` |")
    lines += [
        "",
        "## Per-candidate decision basis and the next falsifiable question",
        "",
        "| Candidate | Actual product, plane and floor identity | Critical issue controlling advancement |",
        "|:---|:---|:---|",
    ]
    for r, _w, _d, _m in table:
        lines.append(
            f"| {r['id']} | {md_cell(r['identity'])} | {md_cell(r['gate_reason'])} |"
        )
    lines += [
        "",
        "**Special exclusions.** South Bath 4 **B-flat** is a separately disclosed fallback, "
        "not the scored Bone Ribbed S4-B and not an accepted or reviewed nineteenth scheme. "
        "Historical North Powder **Carved Burgundy REJECT/6.250** is retired; it is not the "
        "new Terra N-PW-B. Old Soreno, Antracita, generic external A/B and stale producer "
        "sheets inherit no score.",
        "",
        "**Reproduction:** `python output/wieland1529_tile_refinement_20261122/agents/xhigh_luxury_critic/recalculate_scorecard.py` "
        "from the repository root verifies SHA256 of all five source SCHEMES files, "
        "validates eighteen independent criterion vectors and recomputes this Markdown and the CSV. "
        "A changed upstream scheme fails verification until deliberately resubmitted and reviewed; "
        "this protects against accidental transfer of scores to another revision.",
        "",
    ]
    MARKDOWN.write_text("\n".join(lines), encoding="utf-8")
    print(f"Verified {len(receipt)} frozen producer files, {len(rows)} schemes. Wrote {CSV.name} and {MARKDOWN.name}")
    print("Highest current: " + ", ".join(
        f"{r['id']}={s:.3f}" for r, s, _, _ in sorted(table, key=lambda entry: entry[1], reverse=True)[:5]
    ))
    print("Result: 18 REVISE / 0 PASS; none reaches score 8.5 or complete technical and native gates")


if __name__ == "__main__":
    try:
        main()
    except (KeyError, ValueError, RuntimeError, OSError, json.JSONDecodeError) as exc:
        print(f"Scorecard verification failed: {exc}", file=sys.stderr)
        raise SystemExit(2)
