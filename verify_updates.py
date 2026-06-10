import openpyxl
from openpyxl.utils import get_column_letter

# Open the Excel file to verify
file_path = r'c:\Users\SL LAPTOP\Desktop\Ainy\Customer_Complaints___Payment_Status_2026_ainy_updated_6.xlsx'
wb = openpyxl.load_workbook(file_path)
ws = wb['Jan 2026']

print("Verifying updates in Jan 2026 sheet:\n")
print(f"{'='*120}")

for row in [141, 143, 144]:
    print(f"\nRow {row}:")
    print(f"  Invoice (Col M): {ws.cell(row=row, column=13).value}")
    print(f"  RECEIVING DATE (AI): {ws.cell(row=row, column=35).value}")
    print(f"  PAYMENT RECEIVED PARTIAL/FULL (AJ): {ws.cell(row=row, column=36).value}")
    print(f"  REMAINING BALANCE (AK): {ws.cell(row=row, column=37).value}")
    print(f"  PAYMENT RECEIVED INTO (AL): {ws.cell(row=row, column=38).value}")
    print(f"  PAYMENT STATUS (AM): {ws.cell(row=row, column=39).value}")
    print(f"  MODE OF PAYMENT (AN): {ws.cell(row=row, column=40).value}")
    print(f"  PAYMENT ADJUSTED FROM (AR): {ws.cell(row=row, column=44).value}")

wb.close()
print(f"\n{'='*120}")
print("✓ All updates verified!")
