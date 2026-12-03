#!/usr/bin/env python3
"""Build capped answer lists from approved records; prefer green, use yellow only for gaps."""
import csv
from collections import Counter, defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BANK=ROOT/"03_Word_Database"/"master_vocabulary.csv"
OUT=Path(__file__).resolve().parent/"approved_lists"
OUT.mkdir(parents=True,exist_ok=True)
EASY=["name","surname","city","country","food","fruit","color","animal"]
MEDIUM=EASY+["objects","occupation","flower_and_plant","body_parts"]
HARD=["girl_name","boy_name","surname","city","country","food","fruit","color","animal","objects","occupation","flower_and_plant","body_parts","car","famous_people","sport"]
LEVELS={"easy":(EASY,3),"medium":(MEDIUM,5),"hard":(HARD,10)}
FIELDS=["initial_letter","category_id","term","normalized_term","definition","source_title","source_publisher","source_url","source_accessed_at","review_note","acceptance_tier"]

def read_bank():
    with BANK.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))

def eligible(r):
    if r.get("status")!="approved" or r.get("selection_status")!="selected":return False
    if r.get("acceptance_tier") not in ("green","yellow"):return False
    return all((r.get(k) or "").strip() for k in ("term","normalized_term","initial_letter","category_id"))

def main():
    rows=read_bank()
    report=Counter()
    for r in rows:
        if r.get("status")=="approved" and r.get("selection_status")=="selected":
            for k in ("definition","source_title","source_publisher","source_url","source_accessed_at"):
                if not (r.get(k) or "").strip():report["metadata_missing_"+k]+=1
    summary=[]
    for level,(categories,cap) in LEVELS.items():
        buckets=defaultdict(list)
        for r in rows:
            if eligible(r) and level in (r.get("assigned_levels") or "").split(";") and r.get("category_id") in categories:
                buckets[(r["initial_letter"],r["category_id"])].append(r)
        selected=[]
        tier_counts=Counter()
        for key,pool in buckets.items():
            # Green entries always outrank yellow. Stable bank order resolves ties.
            pool.sort(key=lambda r:0 if r["acceptance_tier"]=="green" else 1)
            seen=set()
            for r in pool:
                norm=(r["normalized_term"] or "").strip()
                if norm in seen:
                    report["duplicate_skipped"]+=1
                    continue
                if sum(1 for x in selected if (x["initial_letter"],x["category_id"])==key)>=cap:
                    report["over_cap_skipped"]+=1
                    continue
                seen.add(norm);selected.append(r);tier_counts[r["acceptance_tier"]]+=1
        selected.sort(key=lambda r:(r["initial_letter"],r["category_id"]))
        path=OUT/f"{level}_approved_answers.csv"
        with path.open("w",encoding="utf-8-sig",newline="") as f:
            w=csv.DictWriter(f,fieldnames=FIELDS);w.writeheader()
            w.writerows({k:r.get(k,"") for k in FIELDS} for r in selected)
        summary.append((level,len(selected),tier_counts))
    lines=["# Approved answer-list preflight","",f"Bank records: {len(rows)}",
           "Only approved + selected records with complete term/letter/category identity are eligible. Missing definitions/source fields are metadata gaps reported separately; they do not filter answers because the booklet prints words only.",
           "Green entries are preferred; yellow entries fill remaining slots only when fewer green options exist. Red is excluded.",
           "Per letter/category caps: easy=3, medium=5, hard=10.",
           "No bank status is modified.","","## Output counts"]
    for level,n,t in summary:lines.append(f"- {level}: {n} entries (green={t['green']}, yellow={t['yellow']})")
    lines += ["","## Metadata gaps (reported, not used as an answer filter)"]+[f"- {k}: {v}" for k,v in sorted(report.items())]
    lines += ["","## Files"]+[f"- {level}_approved_answers.csv" for level,_,_ in summary]
    lines += ["","This is the answer-data preflight. The three A6 PDFs are generated separately; source metadata gaps remain documented for any future expanded glossary or full source audit."]
    (OUT/"PREFLIGHT_REPORT.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print("\n".join(lines))
if __name__=="__main__":main()
