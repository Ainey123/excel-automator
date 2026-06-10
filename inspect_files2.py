import pandas as pd
import json

file1 = "00761007345220_05122026111150.xlsx"
df1 = pd.read_excel(file1, header=None)
print("--- BANK STATEMENT TOP 30 ROWS ---")
for i, row in df1.head(30).iterrows():
    print(f"Row {i}:", row.tolist())

file2 = "FAST ENGINEERING MAR - 26 (3).xlsb"
df2 = pd.read_excel(file2, engine='pyxlsb', header=None)
print("\n--- FAST ENG TOP 30 ROWS ---")
for i, row in df2.head(30).iterrows():
    print(f"Row {i}:", row.tolist())
