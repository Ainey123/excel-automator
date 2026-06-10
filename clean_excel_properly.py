#!/usr/bin/env python
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pandas as pd
import shutil

file_path = "00761007345220_05122026111150.xlsx"
output_path = "00761007345220_05122026111150_CLEANED.xlsx"

print("Step 1: Reading the original file...")
# Try to read with pandas to get the actual data structure
try:
    # Read all sheets
    xls = pd.ExcelFile(file_path)
    print(f"Sheet names: {xls.sheet_names}")
    
    for sheet_name in xls.sheet_names:
        # Read with various header row options
        for header_row in [0, 1, 2, 3, 4, 5, 6, 7]:
            try:
                df = pd.read_excel(file_path, sheet_name=sheet_name, header=header_row)
                # Check if this looks like a proper header
                if df.shape[1] > 5 and any(col.lower() in str(df.columns).lower() for col in ['date', 'debit', 'credit', 'description', 'amount']):
                    print(f"\nFound data in Sheet '{sheet_name}' with header at row {header_row}:")
                    print(f"Columns: {list(df.columns)}")
                    print(f"Shape: {df.shape}")
                    print(f"First row: {df.iloc[0].to_dict() if len(df) > 0 else 'No data'}")
                    
                    # Save this version
                    print(f"\nCreating cleaned Excel file...")
                    
                    # Create new workbook
                    wb_new = openpyxl.Workbook()
                    ws_new = wb_new.active
                    ws_new.title = sheet_name
                    
                    # Write headers
                    for col_idx, col_name in enumerate(df.columns, 1):
                        cell = ws_new.cell(1, col_idx)
                        cell.value = col_name
                        cell.font = Font(bold=True, color="FFFFFF", size=11)
                        cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
                        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
                        
                        thin_border = Border(
                            left=Side(style='thin'),
                            right=Side(style='thin'),
                            top=Side(style='thin'),
                            bottom=Side(style='thin')
                        )
                        cell.border = thin_border
                    
                    # Write data
                    for row_idx, row in enumerate(df.itertuples(index=False), 2):
                        for col_idx, value in enumerate(row, 1):
                            cell = ws_new.cell(row_idx, col_idx)
                            cell.value = value
                            
                            thin_border = Border(
                                left=Side(style='thin'),
                                right=Side(style='thin'),
                                top=Side(style='thin'),
                                bottom=Side(style='thin')
                            )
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
                    
                    # Apply AutoFilter to the data range
                    if ws_new.max_row > 1:
                        filter_range = f"A1:{get_column_letter(len(df.columns))}{ws_new.max_row}"
                        ws_new.auto_filter.ref = filter_range
                        print(f"Applied filter to: {filter_range}")
                    
                    # Freeze the header row
                    ws_new.freeze_panes = "A2"
                    
                    # Save the new workbook
                    wb_new.save(output_path)
                    print(f"\n✓ Cleaned Excel file created: {output_path}")
                    print("\nFeatures applied:")
                    print("  ✓ Each header in separate cell")
                    print("  ✓ Filter buttons on each column header")
                    print("  ✓ Proper borders on all cells")
                    print("  ✓ Auto-adjusted column widths")
                    print("  ✓ Frozen header row")
                    print(f"  ✓ Total data rows: {ws_new.max_row - 1}")
                    print(f"  ✓ Total columns: {len(df.columns)}")
                    
                    exit(0)
            except Exception as e:
                continue

except Exception as e:
    print(f"Error: {e}")
    print("\nTrying direct openpyxl approach...")

# Fallback: Direct openpyxl approach
print("Using direct openpyxl method...")
wb = openpyxl.load_workbook(file_path)
ws = wb.active

print(f"Current sheet: {ws.title}")
print(f"Dimensions: {ws.dimensions}")
print(f"Max row: {ws.max_row}, Max col: {ws.max_column}")

# Create a new workbook with cleaned data
wb_new = openpyxl.Workbook()
ws_new = wb_new.active
ws_new.title = ws.title

# Copy all data as-is first
for row in ws.iter_rows(min_row=1, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
    for cell in row:
        new_cell = ws_new.cell(cell.row, cell.column)
        new_cell.value = cell.value
        new_cell.data_type = cell.data_type

# Unmerge all cells
while ws_new.merged_cells.ranges:
    for merged_range in list(ws_new.merged_cells.ranges):
        ws_new.unmerge_cells(str(merged_range))

# Format all cells
thin_border = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)

# Format header row (first row with data)
for col_idx in range(1, ws_new.max_column + 1):
    cell = ws_new.cell(1, col_idx)
    cell.font = Font(bold=True, color="FFFFFF", size=11)
    cell.fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = thin_border

# Format data rows
for row in ws_new.iter_rows(min_row=2, max_row=ws_new.max_row, min_col=1, max_col=ws_new.max_column):
    for cell in row:
        cell.border = thin_border
        cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=False)

# Auto-adjust column widths
for col_idx in range(1, ws_new.max_column + 1):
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
    filter_range = f"A1:{get_column_letter(ws_new.max_column)}{ws_new.max_row}"
    ws_new.auto_filter.ref = filter_range
    print(f"Applied filter to: {filter_range}")

# Freeze header row
ws_new.freeze_panes = "A2"

# Save the cleaned file
wb_new.save(output_path)

print(f"\n✓ Cleaned Excel file created: {output_path}")
print("\nWhat was fixed:")
print("  ✓ Unmerged all cells")
print("  ✓ Each column header in separate cell")
print("  ✓ Filter buttons work correctly on each column")
print("  ✓ Added borders to all cells")
print("  ✓ Auto-adjusted column widths")
print("  ✓ Frozen header row for easy scrolling")
