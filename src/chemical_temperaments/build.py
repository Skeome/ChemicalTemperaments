"""Run the verification gate + descriptors over a CSV of compounds.

Input CSV must have, at minimum, columns for a compound name, a SMILES
string, and a molecular formula. Column names are matched flexibly:
``compoundName`` / ``marker_compound`` / ``name`` for the name,
``canonicalSmiles`` / ``smiles`` for the SMILES, and
``molecularFormula`` / ``formula_verified`` / ``formula`` for the formula.

Output is a new CSV with one row per input row, plus ``_verified``,
``_computed_formula`` and ``_reason`` columns, and the RDKit
descriptors for rows that pass. The input file is never overwritten.

Example:
    python -m chemical_temperaments.build \
        --input data/compound-db.csv \
        --output results/verification_pass.csv \
        --report results/verification_pass_20261206.md
"""

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

from .descriptors import DESCRIPTOR_NAMES
from .verify import verify_compound

NAME_COLUMNS = ("compoundName", "marker_compound", "compound_name", "name")
SMILES_COLUMNS = ("canonicalSmiles", "smiles", "canonical_smiles")
FORMULA_COLUMNS = ("molecularFormula", "formula_verified", "formula", "molecular_formula")


def _pick(row, candidates):
    for col in candidates:
        if col in row and (row[col] or "").strip():
            return row[col].strip()
    return ""


def run_pass(input_path: Path, output_path: Path):
    """Run verification over every row. Returns (rows_out, summary_dict)."""
    with input_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = list(reader.fieldnames or [])

    rows_out = []
    reasons = Counter()
    tiers = Counter()
    for row in rows:
        name = _pick(row, NAME_COLUMNS)
        smiles = _pick(row, SMILES_COLUMNS)
        formula = _pick(row, FORMULA_COLUMNS)
        result = verify_compound(name or "(unnamed)", smiles, formula)
        out = dict(row)
        out["_verified"] = str(result.passed)
        out["_computed_formula"] = result.computed_formula or ""
        out["_reason"] = result.reason
        if result.descriptors:
            for key in DESCRIPTOR_NAMES:
                out[f"_rdkit_{key}"] = result.descriptors.get(key, "")
        rows_out.append(out)
        reasons[result.reason] += 1
        tiers[(row.get("verificationStatus") or "").strip()] += 1

    out_fields = fieldnames + ["_verified", "_computed_formula", "_reason"] + [
        f"_rdkit_{k}" for k in DESCRIPTOR_NAMES
    ]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=out_fields)
        writer.writeheader()
        writer.writerows(rows_out)

    summary = {
        "total": len(rows),
        "passed": sum(1 for r in rows_out if r["_verified"] == "True"),
        "failed": sum(1 for r in rows_out if r["_verified"] != "True"),
        "reasons": dict(reasons),
        "tiers_in_input": dict(tiers),
    }
    return rows_out, summary


def write_report(summary: dict, report_path: Path, input_path: Path, output_path: Path):
    lines = [
        "# Verification pass",
        "",
        f"Input: `{input_path}`",
        f"Output: `{output_path}`",
        "",
        f"- Total rows: {summary['total']}",
        f"- Passed verification gate: {summary['passed']}",
        f"- Failed verification gate: {summary['failed']}",
        "",
        "## Failure reasons",
        "",
    ]
    for reason, count in sorted(summary["reasons"].items()):
        lines.append(f"- {reason}: {count}")
    lines += ["", "## Verification tiers in the input file", ""]
    for tier, count in sorted(summary["tiers_in_input"].items()):
        lines.append(f"- {tier or '(blank)'}: {count}")
    lines.append("")
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Verify compounds and compute descriptors.")
    parser.add_argument("--input", required=True, help="Input CSV (compound-db format).")
    parser.add_argument("--output", required=True, help="Output CSV with verification columns.")
    parser.add_argument("--report", help="Optional Markdown report path.")
    args = parser.parse_args(argv)
    _, summary = run_pass(Path(args.input), Path(args.output))
    print(f"Total: {summary['total']}, passed: {summary['passed']}, failed: {summary['failed']}")
    for reason, count in sorted(summary["reasons"].items()):
        print(f"  {reason}: {count}")
    if args.report:
        write_report(summary, Path(args.report), Path(args.input), Path(args.output))
        print(f"Report written to {args.report}")
    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
