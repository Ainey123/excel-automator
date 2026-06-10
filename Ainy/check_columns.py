#!/usr/bin/env python
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

file_path = "00761007345220_05122026111150.xlsx"

# First, let's see exactly which columns have the numbers
df_raw = pd.read_excel(file_path, sheet_name='Table 1', header=None)

print("Examining rows 7-20 in detail to find Debit/Credit columns:\n")
for idx in range(6, 20):
    print(f"\nRow {idx}:")
    for col_idx in range(len(df_raw.columns)):
        val = df_raw.iloc[idx, col_idx]
        if pd.notna(val):
            print(f"  Col {col_idx}: {val}")

# Look for numeric values
print("\n\nSearching for debit/credit amounts (numeric values)...")
for idx in range(6, 30):
    row = df_raw.iloc[idx]
    for col_idx in range(len(row)):
        val = row[col_idx]
        if pd.notna(val):
            try:
                num = float(val)
                if num > 0:
                    print(f"Row {idx}, Col {col_idx}: {num}")
            except:
                pass
