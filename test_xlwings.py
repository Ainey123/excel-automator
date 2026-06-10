import xlwings as xw
import datetime
import os

excel_path = os.path.abspath("Customer_Complaints___Payment_Status_2026_ainy_updated_6.xlsx")
print(f"Testing xlwings write to: {excel_path}")

app = xw.App(visible=False)
app.display_alerts = False
try:
    wb = app.books.open(excel_path)
    sheet = wb.sheets['May 2026']
    
    # Find last used row in column B
    last_row = sheet.range('B1').end('down').row
    new_row = last_row + 1
    print(f"Last row: {last_row}, Writing to row: {new_row}")
    
    today = datetime.date.today().strftime('%d-%b-%y')
    sheet.range(f'B{new_row}').value = today
    sheet.range(f'C{new_row}').value = "XLWINGS TEST - No Corruption"
    sheet.range(f'F{new_row}').value = "Test Sender"
    sheet.range(f'T{new_row}').value = "This entry was written safely with xlwings"
    sheet.range(f'AP{new_row}').value = "Gmail Auto-Sync"
    
    wb.save()
    print(f"SUCCESS! Row {new_row} written. Open Excel and check May 2026 sheet - NO CORRUPTION!")
finally:
    try:
        wb.close()
    except:
        pass
    app.quit()
