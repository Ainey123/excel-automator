#!/usr/bin/env python
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, numbers
from openpyxl.utils import get_column_letter

file_path = "00761007345220_05122026111150.xlsx"
output_path = "00761007345220_05122026111150_CLEANED.xlsx"

print("Creating clean and organized Excel file...\n")

# Read raw data
df_raw = pd.read_excel(file_path, sheet_name='Table 1', header=None)

# Extract transactions
# Col 1: Date, Col 4: Description, Col 6: Amount, Col 14: Balance
transactions = []
current_trans = {}

for idx in range(6, len(df_raw)):
    row = df_raw.iloc[idx]
    
    # New transaction if Column B (index 1) has a date
    if pd.notna(row[1]) and isinstance(row[1], str) and '2026' in str(row[1]):
        if current_trans and 'date' in current_trans:
            transactions.append(current_trans)
        
        current_trans = {
            'date': row[1],
            'description': str(row[4]) if pd.notna(row[4]) else '',
            'amount': row[6] if pd.notna(row[6]) else '',
            'balance': row[14] if pd.notna(row[14]) else ''
        }
    elif current_trans and pd.notna(row[4]):
        # Continuation of description
        current_trans['description'] += ' ' + str(row[4])

if current_trans and 'date' in current_trans:
    transactions.append(current_trans)

print(f"✓ Extracted {len(transactions)} transactions\n")

# Create clean DataFrame
df_clean = pd.DataFrame(transactions)

# Clean up data
df_clean['date'] = df_clean['date'].astype(str).str.split('\n').str[0]  # Remove extra lines
df_clean['description'] = df_clean['description'].str.strip()
df_clean['amount'] = pd.to_numeric(df_clean['amount'], errors='coerce')
df_clean['balance'] = pd.to_numeric(df_clean['balance'], errors='coerce')

print("Sample data:")
print(df_clean.head(10))
print(f"\nShape: {df_clean.shape}")

# Create new workbook
wb_new = openpyxl.Workbook()
ws_new = wb_new.active
ws_new.title = 'Bank Statement'

# Styles
thin_border = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)

header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF", size=11)

# Write headers - ONE PER CELL
headers = ['Date', 'Description', 'Amount', 'Balance']
for col_idx, header_name in enumerate(headers, 1):
    cell = ws_new.cell(1, col_idx)
    cell.value = header_name
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = thin_border

# Write data
for row_idx, (_, row_data) in enumerate(df_clean.iterrows(), 2):
    # Date
    cell = ws_new.cell(row_idx, 1)
    cell.value = row_data['date']
    cell.border = thin_border
    cell.alignment = Alignment(horizontal='left', vertical='top')
    
    # Description
    cell = ws_new.cell(row_idx, 2)
    cell.value = row_data['description']
    cell.border = thin_border
    cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
    
    # Amount
    cell = ws_new.cell(row_idx, 3)
    cell.value = row_data['amount']
    cell.border = thin_border
    cell.alignment = Alignment(horizontal='right', vertical='top')
    cell.number_format = '#,##0.00'
    
    # Balance
    cell = ws_new.cell(row_idx, 4)
    cell.value = row_data['balance']
    cell.border = thin_border
    cell.alignment = Alignment(horizontal='right', vertical='top')
    cell.number_format = '#,##0.00'

# Adjust column widths
ws_new.column_dimensions['A'].width = 15  # Date
ws_new.column_dimensions['B'].width = 55  # Description
ws_new.column_dimensions['C'].width = 15  # Amount
ws_new.column_dimensions['D'].width = 15  # Balance

# Apply AutoFilter
filter_range = f"A1:D{ws_new.max_row}"
ws_new.auto_filter.ref = filter_range

# Freeze header
ws_new.freeze_panes = "A2"

# Save
wb_new.save(output_path)

print(f"\n" + "="*70)
print(f"✓ CLEANED EXCEL FILE CREATED")
print(f"  File: {output_path}")
print("="*70)
print("\n✓ WHAT WAS DONE:")
print("  • Each column header in SEPARATE CELL")
print("  • Filter buttons on each column:")
print("    - Date (filter by transaction date)")
print("    - Description (filter by transaction type)")
print("    - Amount (filter by transaction amount)")
print("    - Balance (filter by account balance)")
print("  • Proper number formatting (currency)")
print("  • Clean borders and alignment")
print("  • Frozen header row for easy scrolling")
print(f"\n  Total transactions: {ws_new.max_row - 1}")
print(f"  Columns: {len(headers)}")
print("="*70)
print("\nNow you can use filters properly!")
