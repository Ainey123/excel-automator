import openpyxl

file_path = r"c:\Users\SL LAPTOP\Desktop\Ainy\Customer_Complaints___Payment_Status_2026_ainy_updated_6.xlsx"

# Load workbook
wb = openpyxl.load_workbook(file_path)
print("=" * 80)
print("SHEETS FOUND:")
print("=" * 80)
print(wb.sheetnames)

print("\n" + "=" * 80)
print("JAN 2026 - ROWS 141, 143, 144 PAYMENT DATA:")
print("=" * 80)

ws = wb['Jan 2026']
for row_num in [141, 143, 144]:
    m_val = ws[f'M{row_num}'].value
    ai = ws[f'AI{row_num}'].value
    aj = ws[f'AJ{row_num}'].value
    ak = ws[f'AK{row_num}'].value
    al = ws[f'AL{row_num}'].value
    am = ws[f'AM{row_num}'].value
    an = ws[f'AN{row_num}'].value
    ar = ws[f'AR{row_num}'].value
    
    print(f"\nRow {row_num}: {m_val}")
    print(f"  AI{row_num} (RECEIVING DATE): {ai}")
    print(f"  AJ{row_num} (PAYMENT RECEIVED): {aj}")
    print(f"  AK{row_num} (REMAINING BALANCE): {ak}")
    print(f"  AL{row_num} (PAYMENT RECEIVED INTO): {al}")
    print(f"  AM{row_num} (PAYMENT STATUS): {am}")
    print(f"  AN{row_num} (MODE OF PAYMENT): {an}")
    print(f"  AR{row_num} (PAYMENT ADJUSTED FROM): {ar}")

# Extract all invoices from each sheet
print("\n" + "=" * 80)
print("ALL INVOICES BY SHEET:")
print("=" * 80)

all_invoices_by_sheet = {}

for sheet_name in ['Jan 2026', 'Feb 2026', 'Mar 2026', 'April 2026', 'May 2026']:
    if sheet_name not in wb.sheetnames:
        print(f"\n{sheet_name}: NOT FOUND")
        continue
    
    ws = wb[sheet_name]
    invoices = set()
    
    for row in range(2, ws.max_row + 1):
        val = ws[f'M{row}'].value
        if val and isinstance(val, str) and val.strip():
            invoices.add(val.strip())
    
    all_invoices_by_sheet[sheet_name] = sorted(list(invoices))
    
    print(f"\n{sheet_name} - {len(invoices)} unique invoices:")
    for inv in sorted(invoices):
        print(f"  {inv}")

print("\n" + "=" * 80)
print("SUMMARY:")
print("=" * 80)
for sheet_name, invoices in all_invoices_by_sheet.items():
    print(f"{sheet_name}: {len(invoices)} invoices")
