#!/usr/bin/env python
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

file_path = "00761007345220_05122026111150.xlsx"
output_path = "00761007345220_05122026111150_CLEANED.xlsx"

print("Scanning for actual transaction headers...")

# Read all rows to find the actual header row
df_raw = pd.read_excel(file_path, sheet_name='Table 1', header=None)

print(f"Total rows in file: {len(df_raw)}")
print("\nFirst 20 rows:")
for idx, row in df_raw.head(20).iterrows():
    non_null = [str(v)[:30] for v in row if pd.notna(v)]
    print(f"Row {idx}: {non_null}")

# Look for row with common transaction headers
header_row_idx = None
for idx, row in df_raw.iterrows():
    row_str = str(row.values).lower()
    # Check if this looks like a header row
    if any(keyword in row_str for keyword in ['date', 'description', 'debit', 'credit', 'balance']) and idx < 50:
        print(f"\nPossible header row {idx}: {list(row)}")
        header_row_idx = idx
        break

if header_row_idx:
    print(f"\n✓ Found transaction data starting at row {header_row_idx}")
    
    # Read from the actual header row
    df = pd.read_excel(file_path, sheet_name='Table 1', header=header_row_idx, skiprows=range(0, header_row_idx))
    
    print(f"Columns: {list(df.columns)}")
    print(f"Data shape: {df.shape}")
    print(f"\nFirst 5 data rows:")
    print(df.head())
    
    # Remove completely empty rows
    df = df.dropna(how='all')
    
    print(f"\nAfter removing empty rows: {df.shape}")
    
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
    
    # Write headers - ONE PER CELL
    for col_idx, col_name in enumerate(df.columns, 1):
        cell = ws_new.cell(1, col_idx)
        cell.value = col_name
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = thin_border
    
    # Write data rows
    for row_idx, (_, row_data) in enumerate(df.iterrows(), 2):
        for col_idx, value in enumerate(row_data, 1):
            cell = ws_new.cell(row_idx, col_idx)
            cell.value = value
            cell.border = thin_border
            cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=False)
    
    # Auto-adjust column widths
    for col_idx in range(1, len(df.columns) + 1):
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
    
    # Apply AutoFilter - CRITICAL: Must be on actual header row
    if ws_new.max_row > 1:
        filter_range = f"A1:{get_column_letter(len(df.columns))}{ws_new.max_row}"
        ws_new.auto_filter.ref = filter_range
        print(f"\n✓ Applied filter to: {filter_range}")
    
    # Freeze header row
    ws_new.freeze_panes = "A2"
    
    # Save
    wb_new.save(output_path)
    
    print(f"\n✓ NEW Cleaned Excel file created: {output_path}")
    print("\nWhat was done:")
    print("  ✓ Found actual transaction headers (Date, Debit, Credit, etc.)")
    print("  ✓ Each header in SEPARATE CELL")
    print("  ✓ Filter buttons work on EACH COLUMN individually")
    print("  ✓ Removed title/header metadata rows")
    print("  ✓ Proper borders on all cells")
    print("  ✓ Auto-adjusted column widths")
    print("  ✓ Frozen header row for easy scrolling")
    print(f"\n  Total data rows: {ws_new.max_row - 1}")
    print(f"  Total columns: {len(df.columns)}")

else:
    print("\nCould not find clear header row. Using fallback method...")

EOF
