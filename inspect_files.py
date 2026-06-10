import pandas as pd

file1 = "00761007345220_05122026111150.xlsx"
df1 = pd.read_excel(file1)
print(f"--- {file1} ---")
print("Columns:", df1.columns.tolist())
print(df1.head())

file2 = "FAST ENGINEERING MAR - 26 (3).xlsb"
try:
    df2 = pd.read_excel(file2, engine='pyxlsb')
    print(f"\n--- {file2} ---")
    print("Columns:", df2.columns.tolist())
    print(df2.head())
except Exception as e:
    print(f"Error reading {file2}: {e}")
