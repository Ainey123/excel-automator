import pandas as pd
import numpy as np

file1 = "00761007345220_05122026111150.xlsx"
df1 = pd.read_excel(file1, header=None)

all_bank_amounts = set()
for i, row in df1.iterrows():
    for val in row:
        if pd.notnull(val) and isinstance(val, (int, float)):
            all_bank_amounts.add(round(float(val), 2))

file2 = "FAST ENGINEERING MAR - 26 (3).xlsb"
df2 = pd.read_excel(file2, engine='pyxlsb', header=1)
df2.columns = [str(c).strip() for c in df2.columns]

amounts = {}
for i, row in df2.iterrows():
    net_pay = row.get('Sum of Net Payment')
    if pd.notnull(net_pay):
        amt = round(float(net_pay), 2)
        if amt not in amounts:
            amounts[amt] = []
        inv_no = row.get('Invoice Number')
        if pd.notnull(inv_no):
            amounts[amt].append(str(inv_no))

matches = []
for amt in amounts.keys():
    if amt in all_bank_amounts:
        matches.append((amt, amounts[amt]))

print(f"Total Net Payment Amounts in FAST ENG: {len(amounts)}")
print(f"Total numeric values in Bank Statement: {len(all_bank_amounts)}")
print(f"Matches found: {len(matches)}")
for m in matches:
    print(f"Match: {m}")
