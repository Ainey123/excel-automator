import pandas as pd

file_path = r"C:\Users\SL LAPTOP\Desktop\Ainy\Customer Complaints & Payment Status 2026 ainy_updated.xlsx"

try:
    df = pd.read_excel(file_path, header=None, nrows=30)
    print("First 30 rows of the Excel file:")
    print(df.to_string())
except Exception as e:
    print(f"Error reading file: {e}")
