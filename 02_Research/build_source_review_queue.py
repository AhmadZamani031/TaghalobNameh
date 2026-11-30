#!/usr/bin/env python3
"""Create deterministic source/definition verification queues without altering status."""
from __future__ import annotations
import csv
from collections import Counter, defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BANK=ROOT/"03_Word_Database"/"master_vocabulary.csv"
OUT=ROOT/"02_Research"/"source_review_queue"
OUT.mkdir(parents=True,exist_ok=True)
LETTERS="ابتپثجچحخدذرزژسشصضطظعغفقکگلمنوهی"
BASE_FIELDS=["id","initial_letter","category_id","term","normalized_term","level","assigned_levels",
             "selection_status","status","definition","source_title","source_publisher","source_url",
             "source_accessed_at","review_note","rejection_reason","research_batch_id"]
EXTRA=["priority","definition_missing","shared_url","url_group_size","review_reason"]

def main():
    with BANK.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
    candidates=[r for r in rows if r.get("selection_status") in ("selected","reserve")]
    url_counts=Counter(r.get("source_url","").strip() for r in candidates if r.get("source_url","").strip())
    queue=[]
    for r in candidates:
        url=r.get("source_url","").strip()
        shared=url_counts[url]>1 if url else False
        missing=not r.get("definition","").strip()
        reasons=[]
        if missing: reasons.append("missing_definition")
        if not url: reasons.append("missing_source_url")
        if shared: reasons.append("shared_source_requires_individual_evidence")
        if r.get("status")=="needs_review": reasons.append("needs_review_status")
        priority="P1" if r.get("selection_status")=="selected" and (missing or shared or r.get("status")=="needs_review") else ("P2" if r.get("selection_status")=="selected" else "P3_reserve")
        item={k:r.get(k,"") for k in BASE_FIELDS}
        item.update({"priority":priority,"definition_missing":"yes" if missing else "no",
                    "shared_url":"yes" if shared else "no","url_group_size":url_counts[url] if url else 0,
                    "review_reason":";".join(reasons)})
        queue.append(item)
    order={"P1":0,"P2":1,"P3_reserve":2}
    queue.sort(key=lambda r:(order[r["priority"]],r["initial_letter"],r["category_id"],r["term"]))
    fields=BASE_FIELDS+EXTRA
    with (OUT/"master_source_review_queue.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(queue)
    byletter=defaultdict(list)
    for r in queue: byletter[r["initial_letter"]].append(r)
    for letter,items in byletter.items():
        name=f"LETTER_{ord(letter):04X}_review.csv"
        with (OUT/name).open("w",encoding="utf-8-sig",newline="") as f:
            w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(items)
    counts=Counter(r["priority"] for r in queue)
    miss=sum(r["definition_missing"]=="yes" for r in queue)
    shared=sum(r["shared_url"]=="yes" for r in queue)
    groups=sum(n>1 for n in url_counts.values())
    lines=["# Source verification queue","",
           f"Candidates (selected + reserve): {len(queue)}",
           f"Priority counts: P1={counts['P1']}, P2={counts['P2']}, reserve={counts['P3_reserve']}",
           f"Missing definitions: {miss}",
           f"Rows using shared URLs (must obtain individual evidence): {shared}",
           f"Shared URL groups: {groups}; distinct URLs: {len(url_counts)}",
           "Queue is non-destructive; status fields are copied and not changed.",
           "Priority: selected candidates with any unresolved evidence/definition/review issue=P1; selected candidates with no detected issue=P2; reserves=P3.",
           "Review files are split by initial letter. Shared URL reuse is a triage signal, not evidence that the source is invalid.",
           "Only after the individual term/category is supported and required definition/source metadata are adequate should a reviewer set status=approved.",
           "",
           "## Letter batches",""]
    for letter in LETTERS:
        items=byletter.get(letter,[])
        if items:
            lines.append(f"- U+{ord(letter):04X}: {len(items)} candidates (P1={sum(x['priority']=='P1' for x in items)}, reserve={sum(x['priority']=='P3_reserve' for x in items)})")
    (OUT/"QUEUE_README.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
    print("\n".join(lines))
if __name__=="__main__": main()
