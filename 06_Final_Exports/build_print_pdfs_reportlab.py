#!/usr/bin/env python3
"""Build print-ready A6 Persian booklets with proper Arabic shaping and RTL layout."""
import csv, os, math
from pathlib import Path
from xml.sax.saxutils import escape
import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT, TA_CENTER
from reportlab.lib.pagesizes import A6
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.pdfgen.canvas import Canvas

ROOT=Path(__file__).resolve().parents[1]
LISTS=ROOT/"06_Final_Exports"/"approved_lists"
PDFDIR=ROOT/"06_Final_Exports"/"PDF"
PDFDIR.mkdir(exist_ok=True)
FONT=r"C:\Windows\Fonts\Vazir.ttf"
BOLD=r"C:\Windows\Fonts\Vazir-Bold.ttf"
pdfmetrics.registerFont(TTFont("Vazir",FONT))
pdfmetrics.registerFont(TTFont("Vazir-Bold",BOLD))
pdfmetrics.registerFontFamily("Vazir",normal="Vazir",bold="Vazir-Bold",italic="Vazir",boldItalic="Vazir-Bold")
def rtl(s):
    s=str(s or "")
    return get_display(arabic_reshaper.reshape(s),base_dir="R")
def P(s,style,raw=False):
    return Paragraph(s if raw else escape(rtl(s)),style)
LABELS={"name":"اسم","girl_name":"اسم دختر","boy_name":"اسم پسر","surname":"فامیل","city":"شهر","country":"کشور","food":"غذا","fruit":"میوه","color":"رنگ","animal":"حیوان","objects":"اشیا","occupation":"شغل","flower_and_plant":"گل و گیاه","body_parts":"اعضای بدن","car":"ماشین","famous_people":"افراد مشهور","sport":"ورزش"}
LETTERS=list("ابتپثجچحخدذرزژسشصضطظعغفقکگلمنوهی")
LEVELS={
"easy":{"title":"آسان","color":colors.HexColor("#2E7D50"),"pale":colors.HexColor("#EAF2EC"),"cats":["name","surname","city","country","food","fruit","color","animal"],"tips":["حرف بازی را پیدا کن و پاسخ‌های آشنا را مرور کن؛ لازم نیست همه واژه‌ها را حفظ باشی.","اول خانه‌هایی را پر کن که جوابشان را مطمئنی؛ بعد سراغ دسته‌های دشوارتر برو.","هر بار چند حرف را تمرین کن و پاسخ‌ها را با صدای بلند مرور کن تا سریع‌تر به ذهنت برسند."]},
"medium":{"title":"متوسط","color":colors.HexColor("#C69A24"),"pale":colors.HexColor("#F8F1D9"),"cats":["name","surname","city","country","food","fruit","color","animal","objects","occupation","flower_and_plant","body_parts"],"tips":["برای هر حرف چند پاسخ جایگزین یاد بگیر تا در صورت تکراری‌بودن پاسخ اول، گزینه دیگری داشته باشی.","ابتدا جواب‌های قطعی را بنویس و روی یک دسته بیش از اندازه مکث نکن؛ در پایان به خانه‌های خالی برگرد.","پاسخ‌های کمتر شنیده‌شده را تمرین کن، اما پیش از نوشتن از املا و ارتباط آن با دسته مطمئن شو.","حروف را چرخشی مرور کن و واژه‌هایی را که فراموش می‌کنی دوباره تمرین کن."]},
"hard":{"title":"دشوار","color":colors.HexColor("#B84040"),"pale":colors.HexColor("#F7E9E8"),"cats":["girl_name","boy_name","surname","city","country","food","fruit","color","animal","objects","occupation","flower_and_plant","body_parts","car","famous_people","sport"],"tips":["برای هر حرف و دسته، پاسخ‌های اصلی و جایگزین را ذهنی دسته‌بندی کن؛ واژه کم‌کاربرد باید درست و قابل دفاع باشد.","پاسخ متفاوت و معتبر می‌تواند از جواب تکراری ارزشمندتر باشد؛ خاص‌بودن به‌تنهایی دلیل درستی نیست.","پیش از نوشتن، آغاز واژه با حرف درست، ارتباط روشن با دسته و املای پذیرفتنی را بررسی کن.","برای هر خانه زمان تقریبی تعیین کن؛ اگر پاسخی به ذهنت نرسید، عبور کن و در دور پایانی برگرد.","واژه‌های معتبر اما کم‌رایج را از قبل مرور کن؛ پاسخ‌های زرد ممکن است در داوری پذیرفته نشوند."]}}
W,H=A6
M=7*mm
avail=W-2*M
styles={
"title":ParagraphStyle("title",fontName="Vazir-Bold",fontSize=18,leading=25,alignment=TA_CENTER,textColor=colors.HexColor("#263238"),spaceAfter=5),
"subtitle":ParagraphStyle("subtitle",fontName="Vazir-Bold",fontSize=12,leading=18,alignment=TA_CENTER,textColor=colors.HexColor("#263238")),
"body":ParagraphStyle("body",fontName="Vazir",fontSize=8,leading=13,alignment=TA_RIGHT,textColor=colors.HexColor("#263238")),
"tip":ParagraphStyle("tip",fontName="Vazir",fontSize=7.6,leading=12,alignment=TA_RIGHT,textColor=colors.HexColor("#263238"),rightIndent=2),
"cat":ParagraphStyle("cat",fontName="Vazir-Bold",fontSize=7.1,leading=10,alignment=TA_RIGHT,textColor=colors.HexColor("#263238")),
"ans":ParagraphStyle("ans",fontName="Vazir",fontSize=6.5,leading=8.5,alignment=TA_RIGHT,textColor=colors.HexColor("#263238")),
"small":ParagraphStyle("small",fontName="Vazir",fontSize=6.4,leading=9,alignment=TA_RIGHT,textColor=colors.HexColor("#59636A")),
"letter":ParagraphStyle("letter",fontName="Vazir-Bold",fontSize=20,leading=25,alignment=TA_CENTER,textColor=colors.HexColor("#263238")),
"cover":ParagraphStyle("cover",fontName="Vazir-Bold",fontSize=23,leading=32,alignment=TA_CENTER,textColor=colors.white),
}
def load_rows(level):
    with (LISTS/f"{level}_approved_answers.csv").open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def decorate(c,doc,cfg):
    c.saveState()
    col=cfg["color"]
    c.setStrokeColor(col); c.setLineWidth(0.65)
    c.roundRect(4*mm,4*mm,W-8*mm,H-8*mm,3*mm,stroke=1,fill=0)
    # restrained Persian geometric rosette motif
    cx=W/2; cy=H-5.8*mm
    c.setStrokeColor(colors.HexColor("#B79A62")); c.setLineWidth(.45)
    for k in range(8):
        a=math.pi*k/4
        c.line(cx+2.2*mm*math.cos(a),cy+2.2*mm*math.sin(a),cx+4.0*mm*math.cos(a+math.pi/8),cy+4.0*mm*math.sin(a+math.pi/8))
    if doc.page>1:
        c.setFont("Vazir",5.5); c.setFillColor(colors.HexColor("#827967"))
        c.drawRightString(W-7*mm,5.1*mm,rtl("تقلب‌نامه اسم و فامیل"))
        c.drawCentredString(W/2,5.1*mm,str(doc.page-2))
    c.restoreState()
def make_cover(cfg):
    col=cfg["color"]
    story=[Spacer(1,3*mm),P("✦  ❁  ✦",styles["subtitle"]),Spacer(1,1*mm),
           P("تقلب‌نامه",ParagraphStyle("c1",parent=styles["cover"],textColor=col,fontSize=20,leading=25)),
           P("اسم و فامیل",ParagraphStyle("c2",parent=styles["subtitle"],fontSize=13,leading=18)),
           Spacer(1,3*mm)]
    boxdata=[[P("سطح "+cfg["title"],ParagraphStyle("c3",parent=styles["subtitle"],fontSize=16,leading=20,textColor=col))],
             [P("ویژه بازی‌های دورهمی و خانوادگی",styles["small"])]]
    t=Table(boxdata,colWidths=[avail*.78],rowHeights=[12*mm,9*mm],hAlign="CENTER")
    t.setStyle(TableStyle([("BOX",(0,0),(-1,-1),1.2,col),("BACKGROUND",(0,0),(-1,-1),cfg["pale"]),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("ALIGN",(0,0),(-1,-1),"CENTER"),("ROUNDEDCORNERS",[8])]))
    story += [t,Spacer(1,3*mm),P("به نام خداوند جان و خرد",ParagraphStyle("poem",parent=styles["subtitle"],fontSize=9,leading=11,textColor=colors.HexColor("#8A744B"))),Spacer(1,1*mm),P("❁  ✦  ❁",styles["subtitle"]),Spacer(1,2*mm),P("مجموعه تقلب‌نامه · چاپ جیبی A6",styles["small"])]
    return story
def make_tips(cfg):
    story=[P("راهنمای استفاده",ParagraphStyle("h",parent=styles["subtitle"],fontSize=14,leading=20,textColor=cfg["color"])),Spacer(1,2*mm),
    P("این دفترچه برای مرور سریع پاسخ‌ها و تمرین بازی طراحی شده است. پاسخ‌های هر حرف را در دسته مربوط پیدا کن و پیش از بازی، درباره پاسخ‌های قابل قبول با همراهانت توافق کن.",styles["body"]),Spacer(1,3*mm),
    P("ترفندهای سطح "+cfg["title"],ParagraphStyle("h2",parent=styles["subtitle"],fontSize=10,leading=15,textColor=cfg["color"])),Spacer(1,1*mm)]
    for i,tip in enumerate(cfg["tips"],1):
        story.append(P(str(i)+". "+tip,styles["tip"])); story.append(Spacer(1,1.4*mm))
    story += [Spacer(1,2*mm),P("راهنمای رنگ پاسخ‌ها",ParagraphStyle("h3",parent=styles["cat"],fontSize=8.5,textColor=colors.HexColor("#263238"))),Spacer(1,1*mm),
    P("سبز: پاسخ روشن و متعارف.",ParagraphStyle("greenlegend",parent=styles["body"],textColor=colors.HexColor("#279765"))),
    P("زرد: پاسخ معتبر اما کم‌کاربرد یا وابسته به داوری؛ ممکن است پذیرفته نشود.",ParagraphStyle("yellowlegend",parent=styles["body"],textColor=colors.HexColor("#B58116"))),
    Spacer(1,1*mm),P("نامأنوس‌بودن یک واژه به‌تنهایی دلیل هشدار نیست؛ ژاکت و خرخره نمونه واژه‌های درست‌اند که بدون هشدار درج می‌شوند.",styles["small"])]
    return story
def make_letter(letter,cfg,cats,buckets):
    head=Table([[P("حرف «"+letter+"»",styles["letter"])]],colWidths=[avail],rowHeights=[11*mm])
    head.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),cfg["pale"]),("BOX",(0,0),(-1,-1),.7,cfg["color"]),("VALIGN",(0,0),(-1,-1),"MIDDLE")]))
    data=[[P("حرف «"+letter+"»",styles["letter"]),""]]
    for cat in cats:
        entries=buckets.get((letter,cat),[])
        chunks=[]
        for r in entries:
            col="#279765" if r.get("acceptance_tier")=="green" else "#B58116"
            chunks.append(f'<font color="{col}"><b>{rtl(escape(r["term"]))}</b></font>')
        answer="، ".join(chunks) if chunks else "—"
        data.append([Paragraph(answer,styles["ans"]),P(LABELS[cat],styles["cat"])])
    table=Table(data,colWidths=[avail*.76,avail*.24],repeatRows=1,splitByRow=1,hAlign="RIGHT")
    table.setStyle(TableStyle([("SPAN",(0,0),(-1,0)),("BACKGROUND",(0,0),(-1,0),cfg["pale"]),("BOX",(0,0),(-1,0),.7,cfg["color"]),("GRID",(0,1),(-1,-1),.35,colors.HexColor("#D5D0C6")),("BACKGROUND",(1,1),(1,-1),cfg["pale"]),("VALIGN",(0,0),(-1,-1),"MIDDLE"),("ALIGN",(0,0),(-1,-1),"RIGHT"),("LEFTPADDING",(0,0),(-1,-1),3),("RIGHTPADDING",(0,0),(-1,-1),4),("TOPPADDING",(0,0),(-1,-1),1),("BOTTOMPADDING",(0,0),(-1,-1),1)]))
    return [table]
def build(level,cfg):
    rows=load_rows(level); buckets={}
    for r in rows:buckets.setdefault((r["initial_letter"],r["category_id"]),[]).append(r)
    path=PDFDIR/f"TaghalobNameh_{level.upper()}_A6.pdf"
    doc=SimpleDocTemplate(str(path),pagesize=A6,rightMargin=M,leftMargin=M,topMargin=11*mm,bottomMargin=10*mm,title="تقلب‌نامه اسم و فامیل - "+cfg["title"],author="مجموعه تقلب‌نامه")
    story=make_cover(cfg)+[PageBreak()]+make_tips(cfg)
    for letter in LETTERS:
        story += [PageBreak()]+make_letter(letter,cfg,cfg["cats"],buckets)
    story += [PageBreak(),Spacer(1,35*mm),P("پایان دفترچه",ParagraphStyle("end",parent=styles["title"],textColor=cfg["color"])),Spacer(1,7*mm),P("بازی، بهانه‌ای برای باهم‌بودن است.",styles["body"]),Spacer(1,12*mm),P("❁  ✦  ❁",styles["subtitle"])]
    doc.build(story,onFirstPage=lambda c,d:decorate(c,d,cfg),onLaterPages=lambda c,d:decorate(c,d,cfg))
    print(level,path.stat().st_size,"bytes",len(rows),"answers")
for key,cfg in LEVELS.items():build(key,cfg)
