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
            current_txn['Description'] = " ".join(current_txn['Description_lines'])
            if current_txn['Credit'] > 0:
                transactions.append(current_txn)
            
        row_balance = None
        for val in reversed(row.tolist()):
            if pd.notnull(val) and isinstance(val, (int, float)):
                row_balance = float(val)
                break
                
        credit = 0.0
        if row_balance is not None and previous_balance is not None:
            diff = round(row_balance - previous_balance, 2)
            if diff > 0:
                credit = diff
            previous_balance = row_balance
        elif row_balance is not None:
            previous_balance = row_balance
            
        current_txn = {
            'Date': date_val,
            'Description_lines': [],
            'Cheq/Inst#': '',
            'Credit': credit
        }
        
        if pd.notnull(row[4]):
            current_txn['Description_lines'].append(str(row[4]).strip())
                
    elif current_txn is not None:
        if pd.notnull(row[4]):
            current_txn['Description_lines'].append(str(row[4]).strip())

if current_txn and current_txn['Credit'] > 0:
    current_txn['Description'] = " ".join(current_txn['Description_lines'])
    transactions.append(current_txn)

credits_df = pd.DataFrame(transactions)
if len(credits_df) > 0:
    credits_df = credits_df[['Date', 'Description', 'Cheq/Inst#', 'Credit']]
else:
    print("No credits found")
    sys.exit()

print(f"Found {len(credits_df)} credit transactions.")
print("Credits:", credits_df['Credit'].tolist())

file2 = "FAST ENGINEERING MAR - 26 (3).xlsb"
df2 = pd.read_excel(file2, engine='pyxlsb', header=1)
df2.columns = [str(c).strip() for c in df2.columns]

amount_to_invoices = {}
current_payment_no = None
current_invoices = []

for i, row in df2.iterrows():
    pay_no = row.get('Payment No')
    inv_no = row.get('Invoice Number')
    net_pay = row.get('Sum of Net Payment')
    
    if pd.isnull(net_pay):
        continue
        
    net_pay = round(float(net_pay), 2)
    
    if pd.notnull(pay_no) and 'Total' in str(pay_no):
        if current_invoices:
            if net_pay not in amount_to_invoices:
                amount_to_invoices[net_pay] = []
            amount_to_invoices[net_pay].append(", ".join(current_invoices))
        current_payment_no = None
        current_invoices = []
        continue
        
    if pd.notnull(pay_no) and str(pay_no).strip() != '':
        current_payment_no = str(pay_no)
        
    if pd.notnull(inv_no) and str(inv_no).strip() != '' and str(inv_no).strip() != '(blank)':
        inv_str = str(inv_no).strip()
        current_invoices.append(inv_str)
        
        if net_pay not in amount_to_invoices:
            amount_to_invoices[net_pay] = []
        amount_to_invoices[net_pay].append(inv_str)

credits_df['Statement'] = ''
adjusted_amount = 0.0
adjusted_invoices = []
left_amount = 0.0

for i, row in credits_df.iterrows():
    credit_amt = round(float(row['Credit']), 2)
    
    if credit_amt in amount_to_invoices and len(amount_to_invoices[credit_amt]) > 0:
        invs = amount_to_invoices[credit_amt].pop(0)
        stmt = f"Adjusted {credit_amt} - Invoices: {invs}"
        credits_df.at[i, 'Statement'] = stmt
        
        adjusted_amount += credit_amt
        adjusted_invoices.append(invs)
    else:
        left_amount += credit_amt

output_file = "00761007345220_05122026111150_Updated.xlsx"

# Use openpyxl
credits_df.to_excel(output_file, index=False, engine='openpyxl')

print(f"Updated file saved to {output_file}")
print("\n--- SUMMARY ---")
print(f"Total Adjusted Amount: {adjusted_amount:.2f}")
print(f"Total Left Amount: {left_amount:.2f}")
print(f"Invoices Adjusted: {', '.join(adjusted_invoices)}")

with open("summary.txt", "w") as f:
    f.write(f"Total Adjusted Amount: {adjusted_amount:.2f}\n")
    f.write(f"Total Left Amount: {left_amount:.2f}\n")
    f.write(f"Invoices Adjusted: {', '.join(adjusted_invoices)}\n")
