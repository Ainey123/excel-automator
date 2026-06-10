import csv
from pathlib import Path
import datetime
import re

root = Path(r"c:\Users\SL LAPTOP\Desktop\Ainy")
output_path = root / 'invoice_pending_full.csv'

source_files = [
    root / 'Customer Complaints & Payment Status 2026 ainy_updatedmarch.csv',
    root / 'Customer Complaints & Payment Status 2026 ainy_updatedApril.csv',
]

month_names = {
    'january': 'January',
    'february': 'February',
    'march': 'March',
    'april': 'April',
    'may': 'May',
    'june': 'June',
    'july': 'July',
    'august': 'August',
    'september': 'September',
    'october': 'October',
    'november': 'November',
    'december': 'December',
}

def find_header(rows):
    for row in rows:
        if not row:
            continue
        row_lower = [cell.strip().lower() for cell in row]
        if 'sr #' in row_lower and 'complain status' in row_lower:
            return row
    return None


def parse_month_from_date(value):
    if not value:
        return None
    value = value.strip()
    if not value:
        return None
    # simple month name extraction
    lower = value.lower()
    for key, label in month_names.items():
        if key in lower:
            return label
    for fmt in ['%m/%d/%Y', '%m/%d/%y', '%d/%m/%Y', '%d/%m/%y', '%d-%m-%Y', '%d-%m-%y', '%Y-%m-%d', '%d-%b-%y', '%d-%b-%Y', '%b-%d-%Y', '%b-%d-%y', '%d-%B-%Y', '%Y/%m/%d']:
        try:
            return datetime.datetime.strptime(value, fmt).strftime('%B')
        except ValueError:
            pass
    return None

rows_by_month = []
for input_path in source_files:
    if not input_path.exists():
        continue
    with input_path.open('r', encoding='utf-8', errors='replace', newline='') as f:
        reader = csv.reader(f)
        rows = list(reader)

    header = find_header(rows)
    if not header:
        continue

    status_idx = header.index('COMPLAIN STATUS') if 'COMPLAIN STATUS' in header else None
    date_idx = header.index('DATE') if 'DATE' in header else None
    if status_idx is None:
        continue

    invoice_rows = []
    month_label = None
    for row in rows:
        if len(row) <= status_idx:
            continue
        status_value = row[status_idx].strip().lower()
        if 'invoice pending' not in status_value:
            continue
        if not month_label and date_idx is not None and len(row) > date_idx:
            month_label = parse_month_from_date(row[date_idx])
        invoice_rows.append(row)

    if not invoice_rows:
        continue

    if not month_label:
        stem = input_path.stem.lower()
        for key, label in month_names.items():
            if key in stem:
                month_label = label
                break
    if not month_label:
        month_label = 'Unknown'

    rows_by_month.append((month_label, header, invoice_rows))

with output_path.open('w', encoding='utf-8', newline='') as out_file:
    writer = csv.writer(out_file)
    first_block = True
    for month_label, header, invoice_rows in rows_by_month:
        if not first_block:
            writer.writerow([])
        writer.writerow([f'Month: {month_label}'])
        writer.writerow(header)
        for row in invoice_rows:
            if len(row) < len(header):
                row = row + [''] * (len(header) - len(row))
            writer.writerow(row)
        first_block = False

print(f'Created {output_path.name} with {sum(len(rows) for _, _, rows in rows_by_month)} invoice pending rows.')
