import pandas as pd
import datetime
import sys

sys.stdout.reconfigure(encoding='utf-8')

file1 = "00761007345220_05122026111150.xlsx"
df1 = pd.read_excel(file1, header=None)

count = 0
for i, row in df1.iterrows():
    val = row[1]
    if pd.notnull(val) and (isinstance(val, datetime.datetime) or isinstance(val, pd.Timestamp)):
        non_nulls = [(idx, v) for idx, v in enumerate(row) if pd.notnull(v)]
        print(f"Row {i}: {non_nulls}")
        count += 1
        if count > 30:
            break
