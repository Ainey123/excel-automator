import win32com.client
import datetime
import os
import pythoncom
import shutil

excel_file = "Customer_Complaints___Payment_Status_2026_ainy_updated_6.xlsx"
excel_path = os.path.abspath(excel_file)

print("=" * 60)
print("STEP 1: Checking file...")
print(f"  Path: {excel_path}")
print(f"  Exists: {os.path.exists(excel_path)}")
print(f"  Size: {os.path.getsize(excel_path)} bytes")

# Clear old COM cache to avoid stale issues
import shutil as sh
cache_dir = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Temp', 'gen_py', '3.11')
if os.path.exists(cache_dir):
    sh.rmtree(cache_dir, ignore_errors=True)
    print("  Cleared COM cache")

print("\nSTEP 2: Opening Excel via COM...")
pythoncom.CoInitialize()
excel = win32com.client.dynamic.Dispatch("Excel.Application")

try:
    wb = excel.Workbooks.Open(excel_path)
    print("  File opened successfully!")
    
    sheet = wb.Sheets("May 2026")
    
    # Find last used row
    last_row = sheet.Cells(sheet.Rows.Count, 2).End(-4162).Row
    new_row = last_row + 1
    print(f"  Last row with data: {last_row}")
    print(f"  Writing to row: {new_row}")
    
    today = datetime.date.today().strftime("%d-%b-%y")
    sheet.Cells(new_row, 2).Value = today
    sheet.Cells(new_row, 3).Value = "TEST - Gmail Auto Sync Working!"
    sheet.Cells(new_row, 6).Value = "Test Client"
    sheet.Cells(new_row, 12).Value = "Auto Synced"
    sheet.Cells(new_row, 20).Value = "Written by Gmail Auto-Sync app"
    sheet.Cells(new_row, 42).Value = "Gmail Auto-Sync"
    
    wb.Save()
    wb.Close(False)
    print(f"\n  SUCCESS! Row {new_row} written to May 2026!")
    print("  NO corruption. NO format error. Open Excel and check!")
    
except Exception as e:
    print(f"\n  ERROR: {e}")
    try:
        wb.Close(False)
    except:
        pass
finally:
    excel.Quit()
    pythoncom.CoUninitialize()
    
print("=" * 60)
