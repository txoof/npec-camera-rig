"""Convert data/DWs.xlsx (sheet Blad1) to data/dws.csv, values exactly as stored."""
import csv, re, zipfile, xml.etree.ElementTree as ET
from pathlib import Path
here = Path(__file__).resolve().parent.parent
ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
z = zipfile.ZipFile(here/'data'/'DWs.xlsx')
ss = []
if 'xl/sharedStrings.xml' in z.namelist():
    for si in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si', ns):
        ss.append(''.join(t.text or '' for t in si.iter('{%s}t' % ns['m'])))
wb = ET.fromstring(z.read('xl/workbook.xml'))
print([s.get('name') for s in wb.find('m:sheets', ns)])
sh = ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
rows = []
for r in sh.iter('{%s}row' % ns['m']):
    d = {}
    for c in r.findall('m:c', ns):
        col = re.match(r'[A-Z]+', c.get('r')).group()
        v = c.find('m:v', ns)
        if c.get('t') == 's': val = ss[int(v.text)]
        elif c.get('t') == 'inlineStr': val = ''.join(t.text or '' for t in c.iter('{%s}t' % ns['m']))
        else: val = v.text if v is not None else ''
        d[col] = val
    rows.append(d)
cols = [k for k in sorted({k for r in rows for k in r}, key=lambda s: (len(s), s)) if rows[0].get(k, '').strip()]  # drop the unnamed column
with open(here/'data'/'dws.csv', 'w', newline='') as f:
    w = csv.writer(f)
    for r in rows: w.writerow([r.get(c, '') for c in cols])
print(len(rows), 'rows')
