#!/usr/bin/env python
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

file_path = "00761007345220_05122026111150.xlsx"
output_path = "00761007345220_05122026111150_CLEANED.xlsx"

print("Creating clean transaction table...\n")

# Read raw data
df_raw = pd.read_excel(file_path, sheet_name='Table 1', header=None)

# Extract structured transaction data
transactions = []
current_transaction = {}

# Data starts at row 7 (index 6) - Column B has date, E has description, G has amount
for idx in range(6, len(df_raw)):
    row = df_raw.iloc[idx]
    
    # Check if this is a new transaction (has date in column B)
    if pd.notna(row[1]) and isinstance(row[1], str) and '2026' in str(row[1]):
        # Save previous transaction if exists
        if current_transaction:
            transactions.append(current_transaction)
        
        current_transaction = {
            'Date': row[1],
            'Description': row[4] if pd.notna(row[4]) else '',
            'Amount': row[6] if pd.notna(row[6]) else '',
        }
    elif current_transaction and pd.notna(row[4]):
        # Add to description (multi-line descriptions)
        desc = str(current_transaction.get('Description', '')) + ' ' + str(row[4])
        current_transaction['Description'] = desc.strip()

# Add last transaction
if current_transaction:
    transactions.append(current_transaction)

print(f"Extracted {len(transactions)} transactions\n")

if len(transactions) > 0:
    # Create DataFrame
    df_clean = pd.DataFrame(transactions)
    print("Sample transactions:")
    print(df_clean.head(10))
    print(f"\nData shape: {df_clean.shape}")
    
    # Create new workbook
    wb_new = openpyxl.Workbook()
    ws_new = wb_new.active
    ws_new.title = 'Transactions'
    
    # Define styles
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    
    # Write headers - EACH IN SEPARATE CELL
    headers = list(df_clean.columns)
    for col_idx, header_name in enumerate(headers, 1):
        cell = ws_new.cell(1, col_idx)
        cell.value = header_name
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = thin_border
    
    # Write data rows
    for row_idx, (_, row_data) in enumerate(df_clean.iterrows(), 2):
        for col_idx, value in enumerate(row_data, 1):
            cell = ws_new.cell(row_idx, col_idx)
            cell.value = value
            cell.border = thin_border
            cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=False)
    
    # Auto-adjust column widths
    for col_idx in range(1, len(headers) + 1):
        max_length = 0
        column_letter = get_column_letter(col_idx)
        
        for row in ws_new.iter_rows(min_col=col_idx, max_col=col_idx, min_row=1, max_row=ws_new.max_row):
            for cell in row:
                try:
                    if cell.value:
                        max_length = max(max_length, len(str(cell.value)))
                except:
                    pass
        
        adjusted_width = min(max_length + 3, 60)
        ws_new.column_dimensions[column_letter].width = adjusted_width
    
    # Apply AutoFilter to header row and all data
    filter_range = f"A1:{get_column_letter(len(headers))}{ws_new.max_row}"
    ws_new.auto_filter.ref = filter_range
    print(f"\n✓ Applied auto-filter to: {filter_range}")
    
    # Freeze header row
    ws_new.freeze_panes = "A2"
    
    # Save file
    wb_new.save(output_path)
    
    print(f"\n" + "="*60)
    print(f"✓ CLEAN EXCEL FILE CREATED: {output_path}")
    print("="*60)
    print("\nWhat was done:")
    print("  ✓ Each column header in SEPARATE CELL")
    print("  ✓ Filter buttons on: Date | Description | Amount")
    print("  ✓ You can now filter by Date, Description, or Amount")
    print("  ✓ Each filter works independently")
    print("  ✓ Proper borders and formatting")
    print("  ✓ Frozen header row")
    print(f"\n  Total transactions: {ws_new.max_row - 1}")
    print(f"  Columns: {len(headers)}")
    print("="*60)

else:
    print("No transactions found!")
