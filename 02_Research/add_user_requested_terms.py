import csv,openpyxl
from pathlib import Path
from datetime import date
ROOT=Path(__file__).resolve().parents[1]
csvp=ROOT/'03_Word_Database'/'master_vocabulary.csv'; xlsx=ROOT/'03_Word_Database'/'Vocabulary_Manager.xlsx'
rows=list(csv.DictReader(csvp.open(encoding='utf-8-sig',newline='')))
for r in rows:
 if r['term']=='ژاکت' and r['initial_letter']=='ژ':
  r.update({'selection_status':'selected','status':'approved','level':'medium','assigned_levels':'medium;hard','acceptance_tier':'green','definition':'پوشاک جلوباز یا بافتنی نسبتاً ضخیم که بالاتنه را می‌پوشاند.','source_title':'ژاکت - فرهنگ فارسی عمید و دهخدا','source_publisher':'واژه‌یاب','source_url':'https://vajehyab.com/amid/%DA%98%D8%A7%DA%A9%D8%AA','source_accessed_at':date.today().isoformat(),'reviewed_at':date.today().isoformat(),'rejection_reason':'','review_note':'واژه صحیح و رایج پوشاک؛ طبق تصمیم مدیر پروژه در دسته اشیا قرار می‌گیرد. نامأنوس‌بودن در بازی موجب هشدار رنگی نمی‌شود.'})
 if r['term']=='خرخره' and r['initial_letter']=='خ':
  r.update({'selection_status':'selected','status':'approved','level':'medium','assigned_levels':'medium;hard','acceptance_tier':'green','definition':'گلو، حلقوم؛ نای.','source_title':'خرخره - لغت‌نامه دهخدا','source_publisher':'واژه‌یاب','source_url':'https://vajehyab.com/dehkhoda/%D8%AE%D8%B1%D8%AE%D8%B1%D9%87','source_accessed_at':date.today().isoformat(),'reviewed_at':date.today().isoformat(),'rejection_reason':'','review_note':'واژه معتبر برای بخش بدن؛ طبق تصمیم مدیر پروژه پذیرفته شد، هرچند در بازی کمتر به ذهن می‌آید. بدون نشان هشدار.'})
with csvp.open('w',encoding='utf-8-sig',newline='') as f: w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
wb=openpyxl.load_workbook(xlsx);ws=wb['بانک واژگان'];heads=[c.value for c in ws[1]]
for i,r in enumerate(rows,2):
 if r['term'] in ('ژاکت','خرخره') and r['initial_letter'] in ('ژ','خ'):
  for j,h in enumerate(heads,1):
   if h in r: ws.cell(i,j,r[h])
wb.save(xlsx)
print('Two terms approved and synchronized.')
