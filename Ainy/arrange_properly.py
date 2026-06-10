#!/usr/bin/env python
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

file_path = "00761007345220_05122026111150.xlsx"
output_path = "00761007345220_05122026111150_ARRANGED.xlsx"

print("Loading original Excel file and keeping ALL data...\n")

# Load original file
wb = openpyxl.load_workbook(file_path)
ws_orig = wb.active

print(f"Original file:")
print(f"  Sheet: {ws_orig.title}")
print(f"  Total rows: {ws_orig.max_row}")
print(f"  Total columns: {ws_orig.max_column}")
print(f"  Merged cells: {len(list(ws_orig.merged_cells.ranges))}")

# Create new workbook with all data
wb_new = openpyxl.Workbook()
ws_new = wb_new.active
ws_new.title = ws_orig.title

print(f"\nCopying ALL data from original...")

# Copy all cell values and data types
for row in ws_orig.iter_rows(min_row=1, max_row=ws_orig.max_row, min_col=1, max_col=ws_orig.max_column):
    for cell in row:
        new_cell = ws_new.cell(cell.row, cell.column)
        new_cell.value = cell.value
        new_cell.data_type = cell.data_type

print(f"✓ All {ws_orig.max_row} rows copied")

# Unmerge all cells but keep the values
print(f"\nUnmerging cells...")
merged_ranges = list(ws_new.merged_cells.ranges)
for merged_range in merged_ranges:
    ws_new.unmerge_cells(str(merged_range))
print(f"✓ Unmerged {len(merged_ranges)} cell ranges")

# Now apply consistent formatting
print(f"\nApplying formatting...")

thin_border = Border(
    left=Side(style='thin'),
    right=Side(style='thin'),
    top=Side(style='thin'),
    bottom=Side(style='thin')
)

header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
header_font = Font(bold=True, color="FFFFFF", size=10)

# Format first row as header
for col_idx in range(1, ws_new.max_column + 1):
    cell = ws_new.cell(1, col_idx)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    cell.border = thin_border

# Add borders to all cells
for row in ws_new.iter_rows(min_row=2, max_row=ws_new.max_row, min_col=1, max_col=ws_new.max_column):
    for cell in row:
        cell.border = thin_border
        if cell.alignment is None or cell.alignment.wrap_text is None:
            cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=False)

print(f"✓ Formatting applied to all cells")

# Auto-adjust column widths
print(f"\nAdjusting column widths...")
for col_idx in range(1, ws_new.max_column + 1):
    max_length = 0
    column_letter = get_column_letter(col_idx)
    
    for row in ws_new.iter_rows(min_col=col_idx, max_col=col_idx, min_row=1, max_row=ws_new.max_row):
        for cell in row:
            try:
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
            except:
                pass
    
    adjusted_width = min(max_length + 2, 50)
    ws_new.column_dimensions[column_letter].width = adjusted_width

print(f"✓ Column widths adjusted")

# Apply AutoFilter to all data
print(f"\nApplying filters...")
filter_range = f"A1:{get_column_letter(ws_new.max_column)}{ws_new.max_row}"
ws_new.auto_filter.ref = filter_range
print(f"✓ Filter applied to: {filter_range}")

# Freeze header row
ws_new.freeze_panes = "A2"

# Save
wb_new.save(output_path)

print(f"\n" + "="*70)
print(f"✓ COMPLETE - Excel file properly arranged")
print(f"  File: {output_path}")
print("="*70)
print(f"\n✓ WHAT WAS DONE:")
print(f"  • ALL {ws_new.max_row} rows kept (NO data removed)")
print(f"  • ALL {ws_new.max_column} columns kept")
print(f"  • Unmerged all cells - headers now in separate cells")
print(f"  • Added filter buttons to all columns")
print(f"  • Each column filter works independently")
print(f"  • Added borders to all cells")
print(f"  • Auto-adjusted column widths")
print(f"  • Frozen header row")
print("="*70)
