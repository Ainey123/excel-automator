import pandas as pd
import numpy as np
import datetime
import sys

file1 = "00761007345220_05122026111150.xlsx"
df1 = pd.read_excel(file1, header=None)

transactions = []
current_txn = None
previous_balance = None

for i, row in df1.head(20).iterrows():
    if pd.notnull(row[4]) and 'Opening Balance' in str(row[4]):
        for val in reversed(row):
            if pd.notnull(val) and isinstance(val, (int, float)):
                previous_balance = float(val)
                break
        break

for i, row in df1.iterrows():
    date_val = row[1]
    
    if pd.notnull(date_val) and (isinstance(date_val, datetime.datetime) or isinstance(date_val, pd.Timestamp)):
        if current_txn:
            transactions.append(current_txn)
            
        row_balance = None
        for val in reversed(row.tolist()):
            if pd.notnull(val) and isinstance(val, (int, float)):
                row_balance = float(val)
                break
                
        debit = 0.0
        credit = 0.0
        if row_balance is not None and previous_balance is not None:
            diff = round(row_balance - previous_balance, 2)
            if diff > 0:
                credit = diff
            elif diff < 0:
                debit = -diff
            previous_balance = row_balance
        elif row_balance is not None:
            previous_balance = row_balance
            
        current_txn = {
            'Date': date_val,
            'Debit': debit,
            'Credit': credit
        }

if current_txn:
    transactions.append(current_txn)

df_trans = pd.DataFrame(transactions)
debits = df_trans[df_trans['Debit'] > 0]['Debit'].tolist()

file2 = "FAST ENGINEERING MAR - 26 (3).xlsb"
df2 = pd.read_excel(file2, engine='pyxlsb', header=1)
df2.columns = [str(c).strip() for c in df2.columns]

amounts = []
for i, row in df2.iterrows():
    net_pay = row.get('Sum of Net Payment')
    if pd.notnull(net_pay):
        amounts.append(round(float(net_pay), 2))

match_debits = [d for d in debits if d in amounts]
print(f"Matched Debits: {len(match_debits)}")
print(f"Matched Credits: 0") # We know from before
