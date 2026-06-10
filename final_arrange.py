#!/usr/bin/env python
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from copy import copy

file_path = "00761007345220_05122026111150.xlsx"
output_path = "00761007345220_05122026111150_ARRANGED.xlsx"

print("Creating properly arranged Excel file with ALL data...\n")

# Load original
wb_orig = openpyxl.load_workbook(file_path)
ws_orig = wb_orig.active

print(f"Original file analysis:")
print(f"  Rows: {ws_orig.max_row}")
print(f"  Columns: {ws_orig.max_column}")
print(f"  Merged cells count: {len(list(ws_orig.merged_cells.ranges))}\n")

# Create new workbook
wb_new = openpyxl.Workbook()
ws_new = wb_new.active
ws_new.title = ws_orig.title

# Copy ALL data
print("Copying all data...")
for row_idx in range(1, ws_orig.max_row + 1):
    for col_idx in range(1, ws_orig.max_column + 1):
        orig_cell = ws_orig.cell(row_idx, col_idx)
        new_cell = ws_new.cell(row_idx, col_idx)
        
        # Copy value
        new_cell.value = orig_cell.value
        
        # Copy data type
        if orig_cell.data_type:
            new_cell.data_type = orig_cell.data_type
        
        # Copy number format
        if orig_cell.number_format:
            new_cell.number_format = orig_cell.number_format

print(f"✓ All {ws_new.max_row} rows and {ws_new.max_column} columns copied\n")

# Remove all merged cells from new workbook
print("Removing merged cells...")
merged_list = list(ws_new.merged_cells.ranges)
for merged_cell in merged_list:
    ws_new.unmerge_cells(str(merged_cell))
print(f"✓ Unmerged all cells\n")

# Apply consistent formatting to entire sheet
print("Applying formatting...")

thin_border = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)

header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF", size=10)

# Format all cells
for row in ws_new.iter_rows(min_row=1, max_row=ws_new.max_row, min_col=1, max_col=ws_new.max_column):
    for cell in row:
        # Add border
        cell.border = thin_border
        
        # Format first row as header
        if cell.row == 1:
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        else:
            # Data rows
            if cell.alignment is None:
                cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=False)

print("✓ Formatting applied\n")

# Adjust column widths
print("Adjusting column widths...")
for col_idx in range(1, ws_new.max_column + 1):
    max_length = 0
    column_letter = get_column_letter(col_idx)
    
    for row_idx in range(1, min(ws_new.max_row + 1, 1000)):  # Sample first 1000 rows for performance
        cell = ws_new.cell(row_idx, col_idx)
        if cell.value:
            try:
                max_length = max(max_length, len(str(cell.value)))
            except:
                pass
    
    adjusted_width = min(max_length + 2, 50)
    ws_new.column_dimensions[column_letter].width = adjusted_width

print("✓ Column widths adjusted\n")

# Apply filters to ALL columns in row 1
print("Applying auto-filter...")
filter_range = f"A1:{get_column_letter(ws_new.max_column)}{ws_new.max_row}"
ws_new.auto_filter.ref = filter_range
print(f"✓ Filter applied to: {filter_range}\n")

# Freeze header row
ws_new.freeze_panes = "A2"
print("✓ Header row frozen\n")

# Save file
wb_new.save(output_path)

print("="*70)
print("✓✓✓ COMPLETE - Excel file properly arranged")
print("="*70)
print(f"\nFile: {output_path}\n")
print("✓ What was done:")
print(f"  • ALL {ws_new.max_row} rows kept (complete data preserved)")
print(f"  • ALL {ws_new.max_column} columns kept")
print(f"  • All merged cells unmerged")
print(f"  • Headers in separate individual cells")
print(f"  • Filter buttons on ALL column headers")
print(f"  • Each column filter works independently")
print(f"  • Borders on all cells")
print(f"  • Column widths auto-adjusted")
print(f"  • Header row frozen for easy scrolling")
print("="*70)
