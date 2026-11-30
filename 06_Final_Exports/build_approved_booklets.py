#!/usr/bin/env python3
"""Build answer-booklet CSV drafts only from strictly approved vocabulary records.

Never upgrades a record's review status. Records with provisional acceptance,
missing definitions, missing source URLs, or non-selected/reserve status are excluded.
"""
from __future__ import annotations
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANK = ROOT / "03_Word_Database" / "master_vocabulary.csv"
OUT = Path(__file__).resolve().parent / "approved_lists"
OUT.mkdir(parents=True, exist_ok=True)

EASY = ["name", "surname", "city", "country", "food", "fruit", "color", "animal"]
MEDIUM = EASY + ["objects", "occupation", "flower_and_plant", "body_parts"]
HARD = ["girl_name", "boy_name", "surname", "city", "country", "food", "fruit", "color",
         "animal", "objects", "occupation", "flower_and_plant", "body_parts", "car",
         "famous_people", "sport"]
LEVELS = {"easy": (EASY, 3), "medium": (MEDIUM, 5), "hard": (HARD, 10)}
FIELDS = ["initial_letter", "category_id", "term", "normalized_term", "definition",
          "source_title", "source_publisher", "source_url", "source_accessed_at", "review_note", "acceptance_tier"]
LETTERS = list("ابتثجچحخدذرزژسشصضطظعغفقکگلمنوهی") # project-specific sequence; record order used as fallback

def read_rows():
    with BANK.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def assigned_to(row, level):
    return level in (row.get("assigned_levels") or "").split(";")

def eligibility(row):
    reasons = []
    if row.get("status") != "approved": reasons.append("not_approved")
    if row.get("selection_status") != "selected": reasons.append("not_selected")
    if not row.get("term", "").strip(): reasons.append("missing_term")
    if not row.get("initial_letter", "").strip(): reasons.append("missing_letter")
    if not row.get("category_id", "").strip(): reasons.append("missing_category")
    if not row.get("definition", "").strip(): reasons.append("missing_definition")
    if not row.get("source_url", "").strip(): reasons.append("missing_source_url")
    return reasons

def main():
    rows = read_rows()
    report = Counter()
    for row in rows:
        report.update(eligibility(row))
    by_level = {}
    for level, (categories, cap) in LEVELS.items():
        pool = []
        for row in rows:
            reasons = eligibility(row)
            if reasons or not assigned_to(row, level) or row.get("category_id") not in categories:
                continue
            pool.append(row)
        # Preserve bank order, but avoid repeated normalized terms within letter/category.
        used = set()
        selected = []
        counts = Counter()
        for row in pool:
            key = (row["initial_letter"], row["category_id"], row["normalized_term"])
            if key in used:
                report["duplicate_skipped"] += 1
                continue
            if counts[(row["initial_letter"], row["category_id"])] >= cap:
                report["over_cap_skipped"] += 1
                continue
            used.add(key)
            counts[(row["initial_letter"], row["category_id"])] += 1
            selected.append(row)
        by_level[level] = selected
        out_file = OUT / f"{level}_approved_answers.csv"
        with out_file.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows({k:r.get(k,"") for k in FIELDS} for r in selected)
    report_lines = [
        "# Approved vocabulary production preflight",
        f"Bank rows: {len(rows)}",
        f"Eligible answer records by level: " + ", ".join(f"{k}={len(v)}" for k,v in by_level.items()),
        "Eligibility requires status=approved, selection_status=selected, nonempty term/letter/category/definition/source_url, and level assignment.",
        "No record status is changed by this script.",
        "",
        "Exclusion counters (evaluated across bank rows/levels):",
    ]
    report_lines += [f"- {k}: {v}" for k,v in sorted(report.items())]
    report_lines += ["", "Generated CSVs:"] + [f"- approved_lists/{k}_approved_answers.csv" for k in LEVELS]
    report_lines += ["", "Release gate: do not generate or publish final answer booklets until eligible counts are sufficient and the output has been reviewed."]
    (OUT / "PREFLIGHT_REPORT.md").write_text("\n".join(report_lines)+"\n", encoding="utf-8")
    print("\n".join(report_lines))

if __name__ == "__main__":
    main()
