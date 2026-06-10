import openpyxl
from openpyxl.utils import get_column_letter

file_path = "00761007345220_05122026111150.xlsx"
wb = openpyxl.load_workbook(file_path, data_only=True)
ws = wb.active

print("Sheet name:", ws.title)
print("Dimensions:", ws.dimensions)

print("\nFirst 10 rows of data:")
for row_idx in range(1, 11):
    row_data = []
    for col_idx in range(1, min(ws.max_column + 1, 17)):
        cell = ws.cell(row_idx, col_idx)
        val = str(cell.value)[:20] if cell.value else "EMPTY"
        row_data.append(f"{get_column_letter(col_idx)}:{val}")
    print(f"Row {row_idx}: " + " | ".join(row_data))

print("\n\nMerged cells:")
for merged in ws.merged_cells.ranges:
    print(f"  {merged}")

# Find actual headers
print("\n\nLooking for header row with 'Date', 'Debit', 'Credit' etc:")
for row_idx in range(1, 50):
    row_vals = [str(ws.cell(row_idx, col).value) for col in range(1, 17)]
    if any(keyword in str(row_vals).lower() for keyword in ['date', 'debit', 'credit', 'description']):
        print(f"Row {row_idx} might be header: {row_vals}")
