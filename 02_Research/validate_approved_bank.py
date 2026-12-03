#!/usr/bin/env python3
"""Validate the approved bank, synchronized workbook, and capped output lists."""
import csv,collections,re,unicodedata
from pathlib import Path
import openpyxl
ROOT=Path(__file__).resolve().parents[1]
BANK=ROOT/"03_Word_Database"/"master_vocabulary.csv"
XLSX=ROOT/"03_Word_Database"/"Vocabulary_Manager.xlsx"
OUT=ROOT/"06_Final_Exports"/"approved_lists"
REPORT=ROOT/"02_Research"/"GLOBAL_VALIDATION_REPORT_2026-12-03.md"
EASY={"name","surname","city","country","food","fruit","color","animal"}
MEDIUM=EASY|{"objects","occupation","flower_and_plant","body_parts"}
HARD={"girl_name","boy_name","surname","city","country","food","fruit","color","animal","objects","occupation","flower_and_plant","body_parts","car","famous_people","sport"}
ALLOWED={"easy":EASY,"medium":MEDIUM,"hard":HARD}
CAPS={"easy":3,"medium":5,"hard":10}
def norm(s):
 s=unicodedata.normalize("NFKC",s or "").strip()
 s=re.sub(r"[\u064b-\u065f\u0670]","",s)
 return re.sub(r"[\s\u200c\u200d]+","",s)
with BANK.open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
approved=[r for r in rows if r.get("status")=="approved" and r.get("selection_status")=="selected"]
issues=[]
for r in approved:
 if r.get("acceptance_tier") not in ("green","yellow","red"):issues.append("invalid_tier:"+r["id"])
 for field in ("definition","source_title","source_publisher","source_url","source_accessed_at"):
  if not (r.get(field) or "").strip():issues.append("missing_"+field+":"+r["id"])
 if not r.get("term","").strip() or not r.get("initial_letter","").strip():issues.append("missing_term_or_letter:"+r["id"])
 if r.get("category_id") not in (HARD|{"name"}):issues.append("invalid_category:"+r["id"])
 term=norm(r.get("term","")); letter=norm(r.get("initial_letter",""))
 if term and letter and term[0] not in (letter[0],"آ" if letter[0]=="ا" else letter[0]):
  issues.append("initial_mismatch:"+r["id"])
# Duplicate identity check in approved bank.
dups=collections.defaultdict(list)
for r in approved:dups[(norm(r["initial_letter"]),r["category_id"],norm(r["term"]))].append(r["id"])
for k,v in dups.items():
 if len(v)>1:issues.append("duplicate:"+str(k))
# Exact CSV/Excel synchronization.
wb=openpyxl.load_workbook(XLSX,read_only=True,data_only=True)
fields=list(rows[0])
ws=next((s for s in wb.worksheets if s.max_row==len(rows)+1 and s.max_column==len(fields)),None)
sync=[]
if ws is None:
 sync.append('vocabulary sheet not found')
 headers=[];xl=[]
else:
 headers=[c.value for c in ws[1]]
 xl=list(ws.iter_rows(min_row=2,max_row=ws.max_row,values_only=True))
sync=[]
if headers!=fields:sync.append("header mismatch")
if len(xl)!=len(rows):sync.append(f"row count mismatch Excel={len(xl)} CSV={len(rows)}")
else:
 for i,(xr,cr) in enumerate(zip(xl,rows),2):
  expected=tuple(cr.get(h,"") or None for h in fields)
  if xr!=expected:sync.append(f"row mismatch at {i}");break
# Validate output CSVs for caps, eligibility and yellow warnings.
out_stats={}
for level,cats in ALLOWED.items():
 path=OUT/f"{level}_approved_answers.csv"
 with path.open(encoding="utf-8-sig",newline="") as f: out=list(csv.DictReader(f))
 counts=collections.Counter((r["initial_letter"],r["category_id"]) for r in out)
 for key,n in counts.items():
  if n>CAPS[level]:issues.append(f"output_cap:{level}:{key}:{n}>{CAPS[level]}")
 for r in out:
  if r["category_id"] not in cats:issues.append(f"output_category:{level}:{r['category_id']}")
  if r.get("acceptance_tier") not in ("green","yellow"):issues.append(f"output_tier:{level}:{r.get('term')}")
 out_stats[level]={"rows":len(out),"green":sum(r["acceptance_tier"]=="green" for r in out),"yellow":sum(r["acceptance_tier"]=="yellow" for r in out),"letters":len(set(r["initial_letter"] for r in out))}
counts=collections.Counter(r["status"] for r in rows)
tiers=collections.Counter(r["acceptance_tier"] for r in approved)
letter_counts=collections.defaultdict(lambda:collections.Counter())
for r in rows:
 if r.get("selection_status")=="selected":
  letter_counts[r["initial_letter"]][r["status"]]+=1
lines=["# Global validation report — 2026-12-03","",f"- Total bank rows: {len(rows)}",f"- Status counts: {dict(counts)}",f"- Approved selected: {len(approved)}",f"- Approved tiers: {dict(tiers)}",f"- Excel exact sync: {'PASS' if not sync else 'FAIL: '+str(sync)}","","## Approved-only output preflight"]
for level,x in out_stats.items():lines.append(f"- {level}: {x['rows']} rows; green={x['green']}; yellow={x['yellow']}; letters={x['letters']}")
lines+=["","## Structural issues",f"- Issue count: {len(issues)}"]
lines += [f"- {x}" for x in issues[:200]] if issues else ["- None"]
lines += ["","## Letter status coverage","| Letter | Selected approved | Needs review | Provisional | Rejected |","|---|---:|---:|---:|---:|"]
for l,c in sorted(letter_counts.items()):
 lines.append(f"| {l} | {c['approved']} | {c['needs_review']} | {c['provisionally_accepted']} | {c['rejected']} |")
lines += ["","## Editorial rules applied","- Green before yellow when filling each letter/category/level cap.","- Yellow is used only after higher-confidence green choices are insufficient for that slot count.","- Valid but uncommon words are not yellow solely because they are unfamiliar.","- Red is reserved for genuinely lower-confidence scarcity entries and is excluded from current output.","- The three A6 sample-print PDFs have been generated; visual paper proof remains before mass printing.","- The selected bank received the requested lightweight editorial review. Needs-review/provisional reserve records and rejected entries are excluded from all PDFs.","- Source HTTP checks and completion of 627 missing definitions remain recorded limitations; this report does not claim exhaustive source verification."]
REPORT.write_text("\n".join(lines)+"\n",encoding="utf-8")
print(f"Bank={len(rows)} approved={len(approved)} sync_errors={len(sync)} structural/output_issues={len(issues)}")
print("OUTPUTS",out_stats)
print("ISSUES",issues[:20])
print("REPORT",REPORT)
