import csv,openpyxl,sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
root=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((root/"03_Word_Database"/"master_vocabulary.csv").open(encoding="utf-8-sig",newline="")))
fields=list(rows[0])
wb=openpyxl.load_workbook(root/"03_Word_Database"/"Vocabulary_Manager.xlsx",read_only=True,data_only=True)
ws=wb.worksheets[1]
print("excel dimensions",ws.max_row,ws.max_column,"expected",len(rows)+1,len(fields))
headers=[c.value for c in ws[1]]
print("headers_match",headers==fields)
n=0
for i,(er,cr) in enumerate(zip(ws.iter_rows(min_row=2,max_row=ws.max_row,values_only=True),rows),2):
 exp=tuple(cr.get(h,"") or None for h in fields)
 if er!=exp:
  print("MISMATCH row",i,"excel",er[:4],"csv",exp[:4]);n+=1;break
print("sync", "PASS" if n==0 and headers==fields and ws.max_row==len(rows)+1 else "FAIL")
