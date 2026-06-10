import csv, os
from collections import defaultdict

base_dir = r'C:\Users\SL LAPTOP\Desktop\Ainy'

with open(os.path.join(base_dir, 'payment_reconciliation_summary_v2.csv'), 'r', encoding='utf-8') as f:
    reader = csv.reader(f)
    rows = list(reader)

sheet_stats = defaultdict(lambda: {'RECEIVED': 0, 'PENDING': 0})
for r in rows[1:]:
    if len(r) >= 7:
        sheet = r[0]
        status = r[6]
        if status in ('RECEIVED', 'PENDING'):
            sheet_stats[sheet][status] += 1

print('=== SUMMARY BY SHEET ===')
for sheet, stats in sheet_stats.items():
    recv = stats['RECEIVED']
    pend = stats['PENDING']
    print(sheet + ':')
    print('   RECEIVED: ' + str(recv))
    print('   PENDING:  ' + str(pend))
    print('   TOTAL:    ' + str(recv + pend))
    print()

grand_recv = sum(v['RECEIVED'] for v in sheet_stats.values())
grand_pend = sum(v['PENDING'] for v in sheet_stats.values())
print('GRAND TOTAL RECEIVED: ' + str(grand_recv))
print('GRAND TOTAL PENDING:  ' + str(grand_pend))
print('File: payment_reconciliation_summary_v2.csv')
