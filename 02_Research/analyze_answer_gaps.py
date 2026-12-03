import csv,collections,json,sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
root=Path(__file__).resolve().parents[1]
letters=list("ابتپثجچحخدذرزژسشصضطظعغفقکگلمنوهی")
cats={
"easy":["name","surname","city","country","food","fruit","color","animal"],
"medium":["name","surname","city","country","food","fruit","color","animal","objects","occupation","flower_and_plant","body_parts"],
"hard":["girl_name","boy_name","surname","city","country","food","fruit","color","animal","objects","occupation","flower_and_plant","body_parts","car","famous_people","sport"]}
out={}
for level,allowed in cats.items():
 p=root/"06_Final_Exports"/"approved_lists"/f"{level}_approved_answers.csv"
 rows=list(csv.DictReader(p.open(encoding="utf-8-sig",newline="")))
 counts=collections.Counter((r["initial_letter"],r["category_id"]) for r in rows)
 missing=[{"letter":l,"category":c} for l in letters for c in allowed if counts[(l,c)]==0]
 low=[{"letter":l,"category":c,"count":counts[(l,c)]} for l in letters for c in allowed if 0<counts[(l,c)]<({"easy":3,"medium":5,"hard":10}[level])]
 out[level]={"rows":len(rows),"letters":len(set(r["initial_letter"] for r in rows)),"missing":missing,"under_cap":low}
(root/"02_Research"/"answer_gap_analysis.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
for level,x in out.items():
 print(level,"rows",x["rows"],"letters",x["letters"],"missing",len(x["missing"]),"under_cap",len(x["under_cap"]))
 print("MISSING",[(i["letter"],i["category"]) for i in x["missing"]])
