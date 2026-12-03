import csv, shutil, os
from pathlib import Path
from copy import copy
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
ROOT=Path(__file__).resolve().parents[1]
csvp=ROOT/'03_Word_Database'/'master_vocabulary.csv'
xlsx=ROOT/'03_Word_Database'/'Vocabulary_Manager.xlsx'
with csvp.open(encoding='utf-8-sig',newline='') as f:
 rows=list(csv.DictReader(f)); headers=list(rows[0].keys())
# backup outside repo for recovery
backup=Path(os.environ.get('TEMP',str(ROOT)))/'Vocabulary_Manager.pre_sync_backup.xlsx'
shutil.copy2(xlsx,backup)
wb=load_workbook(xlsx)
ws=wb['بانک واژگان']
# Keep worksheet configuration/table/validations; reset the worksheet cell grid only.
header_styles=[copy(ws.cell(1,c)._style) for c in range(1,len(headers)+1)]
header_fills=[copy(ws.cell(1,c).fill) for c in range(1,len(headers)+1)]
header_fonts=[copy(ws.cell(1,c).font) for c in range(1,len(headers)+1)]
header_alignments=[copy(ws.cell(1,c).alignment) for c in range(1,len(headers)+1)]
data_styles=[copy(ws.cell(2,c)._style) for c in range(1,len(headers)+1)]
data_fills=[copy(ws.cell(2,c).fill) for c in range(1,len(headers)+1)]
data_fonts=[copy(ws.cell(2,c).font) for c in range(1,len(headers)+1)]
data_alignments=[copy(ws.cell(2,c).alignment) for c in range(1,len(headers)+1)]
table_list=list(ws.tables.values())
validations=list(ws.data_validations.dataValidation)
# Save validation column references so each validation is resized to CSV exact length.
dv_cols=[]
for dv in validations:
    ranges=list(dv.sqref.ranges)
    col=ranges[0].min_col if ranges else 1
    dv_cols.append(col)
ws._cells.clear()
# Write exact CSV header and rows, copying the existing row styles to preserve visual formatting.
for c,h in enumerate(headers,1):
    cell=ws.cell(1,c,h); cell._style=header_styles[c-1]; cell.fill=header_fills[c-1]; cell.font=header_fonts[c-1]; cell.alignment=header_alignments[c-1]
for i,r in enumerate(rows,2):
    for c,h in enumerate(headers,1):
        cell=ws.cell(i,c,r.get(h,''))
        cell._style=data_styles[c-1]; cell.fill=data_fills[c-1]; cell.font=data_fonts[c-1]; cell.alignment=data_alignments[c-1]
lastrow=len(rows)+1; lastcol=len(headers); ref=f"A1:{get_column_letter(lastcol)}{lastrow}"
# Restore/update Excel table bounds and filters.
for t in table_list:
    t.ref=ref
    if t.autoFilter: t.autoFilter.ref=ref
ws.auto_filter.ref=ref
# Resize validations to the exact current data range while retaining their rules.
for dv,col in zip(validations,dv_cols):
    dv.sqref=f"{get_column_letter(col)}2:{get_column_letter(col)}{lastrow}"
ws.freeze_panes='A2'
wb.save(xlsx)
# Verify full row-by-row synchronization
check=load_workbook(xlsx,read_only=True,data_only=True)
sheet=check['بانک واژگان']
assert sheet.max_row==lastrow, (sheet.max_row,lastrow)
assert sheet.max_column==lastcol, (sheet.max_column,lastcol)
excel_rows=list(sheet.iter_rows(min_row=2,max_row=lastrow,values_only=True))
for i,(er,cr) in enumerate(zip(excel_rows,rows),2):
    expected=tuple(cr.get(h,'') or None for h in headers)
    if er!=expected:
        raise AssertionError(f"CSV/Excel mismatch at row {i}")
print(f"Excel rebuilt and verified: {len(rows)} data records; {len(headers)} columns; backup at {backup}")
