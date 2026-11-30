import csv, json, shutil
from pathlib import Path
from datetime import date
import openpyxl
ROOT=Path(__file__).resolve().parents[1]
csvp=ROOT/'03_Word_Database'/'master_vocabulary.csv'
xlsx=ROOT/'03_Word_Database'/'Vocabulary_Manager.xlsx'
rows=list(csv.DictReader(csvp.open(encoding='utf-8-sig',newline='')))
old_fields=list(rows[0].keys())
if 'acceptance_tier' not in old_fields:
    fields=old_fields+['acceptance_tier']
else: fields=old_fields
# Candidate status approval set for selected entries on letter ظ; reviewed individually with web sources.
approved_terms={
 'ظفر','ظاهر','ظافر','ظهیر','ظهیرالدین','ظریفه','ظهیره','ظفردخت',
 'ظفری','ظهیری','ظفرقندی','ظهران','ظرف','ظرف‌شور',
 'ظریفه غفاری','ظهیرالدوله','ظهیرالدین فاریابی'
}
# map source metadata by category and term
sources={
 'name':('فهرست نام‌های پسر با ظ - ستاره','ستاره','https://setare.com/fa/news/227338/'),
 'boy_name':('فهرست نام‌های پسر با ظ - ستاره و مهدرو','ستاره؛ مهدرو','https://setare.com/fa/news/227338/'),
 'girl_name':('نام‌های دختر و پسر با حرف ظ','مهدرو','https://mahdroo.ir/baby-names/letter-%D8%B8'),
 'surname':('لغت‌نامه دهخدا و منابع نام خانوادگی','واژه‌یاب؛ موندونومو؛ تسنیم','https://vajehyab.com/dehkhoda/%D8%B8%D9%81%D8%B1%DB%8C'),
 'city':('مدينة الظهران - سعودپدیا','Saudipedia','https://saudipedia.com/%D9%85%D8%AF%D9%8A%D9%86%D8%A9-%D8%A7%D9%84%D8%B8%D9%87%D8%B1%D8%A7%D9%86'),
 'objects':('ظرف - لغت‌نامه دهخدا','واژه‌یاب','https://vajehyab.com/dehkhoda/%D8%B8%D8%B1%D9%81'),
 'occupation':('آگهی‌های استخدام ظرف‌شور','گیلان استخدام؛ کاریابی تهران؛ ای استخدام','https://telegram.me/s/gilanestekhdam?after=18271'),
 'famous_people':('منابع زندگی‌نامه و تاریخ','وزارت خارجه آمریکا؛ ویکیجو؛ دواوین؛ مجیران','https://2017-2021.state.gov/attack-on-afghan-female-mayor-zarifa-ghafari/'),
}
special={
 'ظفر':('https://ninitiny.com/names/%D8%B8%D9%81%D8%B1/','نام پسرانه؛ معنی نصرت و پیروزی'),
 'ظاهر':('https://setare.com/fa/news/227338/','نام پسر؛ معنی آشکار و نمایان'),
 'ظافر':('https://mahdroo.ir/baby-names/name/16143/%D8%B8%D8%A7%D9%81%D8%B1','نام پسر؛ معنی پیروز'),
 'ظهیر':('https://mahdroo.ir/baby-names/name/16182/%D8%B8%D9%87%DB%8C%D8%B1','نام پسر؛ پشتیبان و یاور'),
 'ظهیرالدین':('https://setare.com/fa/news/227338/','نام پسر؛ پشتیبان دین'),
 'ظریفه':('https://mahdroo.ir/baby-names/letter-%D8%B8','نام دخترانه؛ مؤنث ظریف'),
 'ظهیره':('https://mahdroo.ir/baby-names/letter-%D8%B8','نام دخترانه؛ مؤنث ظهیر'),
 'ظفردخت':('https://mahdroo.ir/baby-names/letter-%D8%B8','نام دخترانه مرکب ظفر + دخت'),
 'ظفری':('https://vajehyab.com/dehkhoda/%D8%B8%D9%81%D8%B1%DB%8C','نسبت به ظفر؛ شواهد کاربرد نام خانوادگی'),
 'ظهیری':('https://mondonomo.ai/surname/%D8%B8%D9%87%DB%8C%D8%B1%DB%8C','نام خانوادگی مستند'),
 'ظفرقندی':('https://www.tasnimnews.ir/fa/news/1403/05/21/3138188/','نام خانوادگی؛ خبر و منابع رسمی'),
 'ظهران':('https://saudipedia.com/%D9%85%D8%AF%D9%8A%D9%86%D8%A9-%D8%A7%D9%84%D8%B8%D9%87%D8%B1%D8%A7%D9%86','شهر در عربستان سعودی'),
 'ظرف':('https://vajehyab.com/dehkhoda/%D8%B8%D8%B1%D9%81','واژه عمومی برای نگهدارنده/وسیله'),
 'ظریفه غفاری':('https://2017-2021.state.gov/attack-on-afghan-female-mayor-zarifa-ghafari/','شهردار افغان و شخصیت عمومی'),
 'ظرف‌شور':('https://telegram.me/s/gilanestekhdam?after=18271','عنوان شغلی درست اما کمتر رایج؛ درجه پذیرش زرد'),
 'ظهیرالدوله':('https://wikijoo.ir/index.php/%D8%B8%D9%87%DB%8C%D8%B1%D8%A7%D9%84%D8%AF%D9%88%D9%84%D9%87%D8%8C_%D8%B9%D9%84%DB%8C_%D8%AE%D8%A7%D9%86_%D8%AF%D9%88%D9%84%D9%88_%28%D8%AA%D9%87%D8%B1%D8%A7%D9%86_%DB%B1%DB%B2%DB%B8%DB%B1%D9%80%DB%B1%DB%B3%DB%B4%DB%B2%D9%82%29','شخصیت تاریخی'),
 'ظهیرالدین فاریابی':('https://dawawin.ir/zahir/','شاعر ایرانی قرن ششم')
}
count=0
for r in rows:
    tier=r.get('acceptance_tier','green') or 'green'
    if r.get('initial_letter')=='ظ' and r.get('selection_status')=='selected' and r.get('term') in approved_terms:
        # only approval candidates reviewed; weak acceptance marked yellow
        r['status']='approved'
        r['acceptance_tier']='yellow' if r.get('term')=='ظرف‌شور' else 'green'
        r['reviewed_at']=date.today().isoformat()
        r['rejection_reason']=''
        url,note=special.get(r['term'],(sources.get(r['category_id'],sources['name'])[2],'')) 
        title,publisher,defaulturl=sources.get(r['category_id'],sources['name'])
        r['source_title']=title
        r['source_publisher']=publisher
        r['source_url']=url
        r['source_accessed_at']=date.today().isoformat()
        r['definition']=note or r.get('definition') or ('نام معتبر با کاربرد مستند' if r['category_id'] in ['name','boy_name','girl_name','surname'] else 'مدخل دارای کاربرد مستند')
        r['review_note']='داوری مستقل مدل، بررسی منابع و کاربرد؛ '+note+(' درجه پذیرش زرد: عنوان شغلی درست اما کمتر رایج و ممکن است داور بازی نپذیرد.' if r['term']=='ظرف‌شور' else '')
        count+=1
    elif r.get('initial_letter')=='ظ' and r.get('selection_status')=='reserve' and r.get('term') in ('ظفرداد','ظهور'):
        r['acceptance_tier']='yellow'
        r['review_note']='نامزد ذخیره؛ کاربرد نام و ثبت‌نام رسمی در شواهد موجود قطعی نیست. در بانک انتشار استفاده نشود تا بررسی تکمیلی.'
    elif 'acceptance_tier' not in r:
        r['acceptance_tier']=tier
# write CSV fields, preserving other columns
with csvp.open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
# XLSX: update vocabulary sheet, preserve formatting by inserting header/cells at end
wb=openpyxl.load_workbook(xlsx)
ws=wb['بانک واژگان']
headers=[c.value for c in ws[1]]
if 'acceptance_tier' not in headers:
    col=len(headers)+1
    ws.cell(1,col,'acceptance_tier')
else: col=headers.index('acceptance_tier')+1
for i,r in enumerate(rows,2):
    ws.cell(i,col,r.get('acceptance_tier','green'))
wb.save(xlsx)
print('Rows approved on letter ZHA:',count)
print('status counts:',json.dumps(__import__('collections').Counter(r['status'] for r in rows),ensure_ascii=True))
print('tier counts:',json.dumps(__import__('collections').Counter(r['acceptance_tier'] for r in rows),ensure_ascii=True))
print('XLSX sheet rows:',ws.max_row,'cols:',ws.max_column)
