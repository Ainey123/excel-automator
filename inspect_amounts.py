import pandas as pd
import json

file1 = "00761007345220_05122026111150_Updated.xlsx"
df1 = pd.read_excel(file1)
print("--- BANK STATEMENT CREDITS ---")
print(df1['Credit'].tolist())

file2 = "FAST ENGINEERING MAR - 26 (3).xlsb"
df2 = pd.read_excel(file2, engine='pyxlsb', header=1)
df2.columns = [str(c).strip() for c in df2.columns]

amounts = []
for i, row in df2.iterrows():
    net_pay = row.get('Sum of Net Payment')
    if pd.notnull(net_pay):
        amounts.append(round(float(net_pay), 2))

print("--- FAST ENG AMOUNTS ---")
print(sorted(list(set(amounts))))
