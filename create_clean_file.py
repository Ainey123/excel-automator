#!/usr/bin/env python
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

file_path = "00761007345220_05122026111150.xlsx"
output_path = "00761007345220_05122026111150_CLEANED.xlsx"

print("Reading the bank statement file...")

# Read the raw data
df_raw = pd.read_excel(file_path, sheet_name='Table 1', header=None)

# The structure seems to be:
# Rows 0-4: Header/metadata
# Row 4: Column names (Date)
# Row 5: Opening Balance
# Rows 6+: Transaction data with description in multiple rows

# Extract headers from row 4
headers = ['Date', 'Description', 'Debit', 'Credit', 'Balance']

# Start collecting data from row 6 onwards
data_rows = []
current_row = {}
row_number = 6

print("\nExtracting transaction data...")
for idx in range(6, len(df_raw)):
    row = df_raw.iloc[idx]
    
    # Skip completely empty rows
    if pd.isna(row[0]) and pd.isna(row[1]) and pd.isna(row[2]):
        continue
    
    # Check if this starts a new transaction (has date and amount)
    if pd.notna(row[0]) and isinstance(row[0], str) and '2026' in str(row[0]):
        if current_row:
            data_rows.append(current_row)
        current_row = {
            'Date': row[0],
            'Description': row[1] if pd.notna(row[1]) else '',
            'Debit': row[2] if pd.notna(row[2]) else '',
            'Credit': row[3] if pd.notna(row[3]) else '',
            'Balance': row[4] if pd.notna(row[4]) else ''
        }
    elif current_row and pd.notna(row[0]):
        # This is a continuation of description
        current_row['Description'] = str(current_row['Description']) + ' ' + str(row[0])

if current_row:
    data_rows.append(current_row)

print(f"Extracted {len(data_rows)} transactions")

if len(data_rows) > 0:
    # Create DataFrame from extracted data
    df_clean = pd.DataFrame(data_rows)
    print(f"Data shape: {df_clean.shape}")
    print(f"Columns: {list(df_clean.columns)}")
    print(f"\nFirst 5 rows:")
    print(df_clean.head())
    
    # Create clean Excel file
    wb_new = openpyxl.Workbook()
    ws_new = wb_new.active
    ws_new.title = 'Table 1'
    
    # Setup styles
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    
    # Write headers - ONE IN EACH CELL
    for col_idx, col_name in enumerate(df_clean.columns, 1):
        cell = ws_new.cell(1, col_idx)
        cell.value = col_name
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
    for col_idx in range(1, len(df_clean.columns) + 1):
        max_length = 0
        column_letter = get_column_letter(col_idx)
        
        for row in ws_new.iter_rows(min_col=col_idx, max_col=col_idx):
            for cell in row:
                try:
                    if cell.value:
                        max_length = max(max_length, len(str(cell.value)))
                except:
                    pass
        
        adjusted_width = min(max_length + 2, 50)
        ws_new.column_dimensions[column_letter].width = adjusted_width
    
    # Apply AutoFilter
    if ws_new.max_row > 1:
        filter_range = f"A1:{get_column_letter(len(df_clean.columns))}{ws_new.max_row}"
        ws_new.auto_filter.ref = filter_range
        print(f"\n✓ Applied filter to: {filter_range}")
    
    # Freeze header row
    ws_new.freeze_panes = "A2"
    
    # Save
    wb_new.save(output_path)
    
    print(f"\n✓ CLEAN Excel file created: {output_path}")
    print("\nEach column has its own filter button:")
    print("  ✓ Date (with filter)")
    print("  ✓ Description (with filter)")
    print("  ✓ Debit (with filter)")
    print("  ✓ Credit (with filter)")
    print("  ✓ Balance (with filter)")
    print(f"\n  Total transactions: {ws_new.max_row - 1}")
    print(f"  Total columns: {len(df_clean.columns)}")
else:
    print("Could not extract transaction data")
