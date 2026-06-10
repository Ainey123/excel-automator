#!/usr/bin/env python
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import shutil
import os
import time

file_path = "00761007345220_05122026111150.xlsx"
temp_path = "00761007345220_05122026111150_temp.xlsx"

# Copy to temp file to avoid permission issues
if os.path.exists(temp_path):
    os.remove(temp_path)
shutil.copy(file_path, temp_path)
print(f"Temp file created: {temp_path}")

# Load the temp file
wb = openpyxl.load_workbook(temp_path)

print(f"Sheet names: {wb.sheetnames}\n")

# Process each sheet
for sheet_name in wb.sheetnames:
    ws = wb[sheet_name]
    print(f"Processing sheet: {sheet_name}")
    print(f"  Dimensions: {ws.dimensions}")
    print(f"  Max row: {ws.max_row}, Max col: {ws.max_column}")
    
    # Remove existing auto filter if any
    if ws.auto_filter:
        ws.auto_filter.ref = None
        print(f"  Removed existing auto filter")
    
    # Get header row
    header_row = 1
    headers = []
    for cell in ws[header_row]:
        headers.append(cell.value)
    
    if headers and headers[0] is not None:
        print(f"  Headers found: {headers}")
        
        # Apply formatting to header row
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Format headers with blue background and white text
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        
        for col_idx, cell in enumerate(ws[header_row], 1):
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
            cell.border = thin_border
        
        # Auto-adjust column widths and add borders to all data
        for col_idx in range(1, ws.max_column + 1):
            max_length = 0
            column_letter = get_column_letter(col_idx)
            
            # Calculate max length for column width
            for row in ws.iter_rows(min_col=col_idx, max_col=col_idx, min_row=1, max_row=ws.max_row):
                for cell in row:
                    try:
                        if cell.value:
                            max_length = max(max_length, len(str(cell.value)))
                    except:
                        pass
            
            adjusted_width = min(max_length + 2, 50)  # Cap at 50
            ws.column_dimensions[column_letter].width = adjusted_width
            
            # Apply borders to all cells
            for row in ws.iter_rows(min_col=col_idx, max_col=col_idx, min_row=2, max_row=ws.max_row):
                for cell in row:
                    cell.border = thin_border
                    cell.alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
        
        # Apply auto filter
        if ws.max_row > 1:  # Only if there's data
            filter_range = f"A1:{get_column_letter(ws.max_column)}{ws.max_row}"
            ws.auto_filter.ref = filter_range
            print(f"  Applied auto filter to: {filter_range}")
        
        # Freeze the header row
        ws.freeze_panes = "A2"
        print(f"  Frozen header row")
    
    print()

# Save to temp file first
wb.save(temp_path)
print(f"\n✓ Temp file saved: {temp_path}")

# Replace original file
import time
time.sleep(1)
try:
    if os.path.exists(file_path):
        os.remove(file_path)
    shutil.move(temp_path, file_path)
    print(f"✓ Original file updated: {file_path}")
except Exception as e:
    print(f"Note: Could not replace original file. Please close Excel and run again.")
    print(f"Temp file available at: {temp_path}")
    print(f"Error: {e}")

print("Changes made:")
print("  ✓ Applied filters to all sheets")
print("  ✓ Formatted headers (blue background, white bold text)")
print("  ✓ Auto-adjusted column widths")
print("  ✓ Added borders to all cells")
print("  ✓ Froze header row for easy scrolling")
print("  ✓ Centered and aligned content properly")
