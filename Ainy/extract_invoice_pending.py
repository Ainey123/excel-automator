import csv
from pathlib import Path
import datetime

root = Path(r"c:\Users\SL LAPTOP\Desktop\Ainy")
out_path = root / 'invoice_pending.csv'

month_names = {
    'january': 1, 'february': 2, 'march': 3, 'april': 4,
    'may': 5, 'june': 6, 'july': 7, 'august': 8,
    'september': 9, 'october': 10, 'november': 11, 'december': 12,
}

patterns = [
    '%m/%d/%Y', '%m/%d/%y', '%d/%m/%Y', '%d/%m/%y',
    '%d-%m-%Y', '%d-%m-%y', '%Y-%m-%d', '%d-%b-%y', '%d-%b-%Y',
    '%b-%d-%Y', '%b-%d-%y', '%d-%B-%Y', '%Y/%m/%d', '%d/%b/%Y',
]


def parse_month(date_str):
    if not date_str:
        return None
    date_str = date_str.strip()
    for fmt in patterns:
        try:
            return datetime.datetime.strptime(date_str, fmt).strftime('%B')
        except ValueError:
            continue
    lower = date_str.lower()
    for name in month_names:
        if name in lower:
            return name.capitalize()
    return None

rows = []
for path in sorted(root.glob('*.csv')):
    if path.name == out_path.name:
        continue
    try:
        lines = path.read_text(encoding='utf-8', errors='replace').splitlines()
    except OSError:
        continue

    for line in lines:
        if 'invoice pending' not in line.lower():
            continue
        try:
            fields = next(csv.reader([line]))
        except csv.Error:
            fields = [line]
        if len(fields) < 3:
            continue
        status = None
        for field in fields:
            if 'invoice pending' in str(field).lower():
                status = field.strip()
                break
        if not status:
            continue
        date = fields[1].strip() if len(fields) > 1 else ''
        month = parse_month(date)
        if not month:
            stem = path.stem.lower()
            for name in month_names:
                if name in stem:
                    month = name.capitalize()
                    break
        if not month:
            month = datetime.datetime.fromtimestamp(path.stat().st_mtime).strftime('%B')
        rows.append({
            'Source File': path.name,
            'Source Month': month,
            'Date': date,
            'Invoice Status': status,
            'Original Row': line,
        })

with out_path.open('w', encoding='utf-8', newline='') as outf:
    writer = csv.DictWriter(outf, fieldnames=['Source File', 'Source Month', 'Date', 'Invoice Status', 'Original Row'])
    writer.writeheader()
    writer.writerows(rows)

print(f'Created {out_path.name} with {len(rows)} rows.')
