import pandas as pd
import numpy as np
import datetime
import sys

# 1. Parse Bank Statement
file1 = "00761007345220_05122026111150.xlsx"
df1 = pd.read_excel(file1, header=None)

transactions = []
current_txn = None

for i, row in df1.iterrows():
    date_val = row[1]
    
    # Check if this row starts a new transaction
    if pd.notnull(date_val) and (isinstance(date_val, datetime.datetime) or isinstance(date_val, pd.Timestamp)):
        # Save previous transaction if it is a CREDIT transaction
        if current_txn and current_txn['Credit'] > 0:
            current_txn['Description'] = " ".join(current_txn['Description_lines'])
            transactions.append(current_txn)
            
        current_txn = {
            'Date': date_val,
            'Description_lines': [],
            'Cheq/Inst#': '',
            'Credit': 0.0
        }
        
        # Add description from this row
        if pd.notnull(row[4]):
            current_txn['Description_lines'].append(str(row[4]).strip())
            
        # Add Cheq/Inst if present (usually in col 6 if not a number)
        if pd.notnull(row[6]) and isinstance(row[6], str):
            current_txn['Cheq/Inst#'] = str(row[6]).strip()
            
        # Extract Credit
        # We saw Credit is typically in col 13
        if len(row) > 13 and pd.notnull(row[13]):
            try:
                current_txn['Credit'] = float(row[13])
            except:
                pass
                
    elif current_txn is not None:
        # Continuation of previous transaction
        if pd.notnull(row[4]):
            current_txn['Description_lines'].append(str(row[4]).strip())
            
# Save the last transaction
if current_txn and current_txn['Credit'] > 0:
    current_txn['Description'] = " ".join(current_txn['Description_lines'])
    transactions.append(current_txn)

# Create DataFrame for credits
credits_df = pd.DataFrame(transactions)
if len(credits_df) > 0:
    credits_df = credits_df[['Date', 'Description', 'Cheq/Inst#', 'Credit']]
else:
    print("No credit transactions found. Please check column indices.")
    sys.exit()

print(f"Found {len(credits_df)} credit transactions.")

# 2. Parse FAST ENGINEERING MAR - 26 (3).xlsb
file2 = "FAST ENGINEERING MAR - 26 (3).xlsb"
df2 = pd.read_excel(file2, engine='pyxlsb', header=1) # headers are at row 1 (0-indexed)

# Clean up column names just in case
df2.columns = [str(c).strip() for c in df2.columns]

# Build a mapping of Amount -> List of Invoice Numbers
# We need to handle both individual invoices and total payments.
amount_to_invoices = {}

current_payment_no = None
current_invoices = []
current_total = 0.0

for i, row in df2.iterrows():
    pay_no = row.get('Payment No')
    inv_no = row.get('Invoice Number')
    net_pay = row.get('Sum of Net Payment')
    
    if pd.isnull(net_pay):
        continue
        
    net_pay = round(float(net_pay), 2)
    
    if pd.notnull(pay_no) and 'Total' in str(pay_no):
        # This is a total row
        if current_invoices:
            # Save the total amount with all accumulated invoices
            if net_pay not in amount_to_invoices:
                amount_to_invoices[net_pay] = []
            amount_to_invoices[net_pay].append(", ".join(current_invoices))
        # Reset for next block
        current_payment_no = None
        current_invoices = []
        continue
        
    if pd.notnull(pay_no) and str(pay_no).strip() != '':
        current_payment_no = str(pay_no)
        
    if pd.notnull(inv_no) and str(inv_no).strip() != '' and str(inv_no).strip() != '(blank)':
        inv_str = str(inv_no).strip()
        current_invoices.append(inv_str)
        
        # Also map the individual invoice amount
        if net_pay not in amount_to_invoices:
            amount_to_invoices[net_pay] = []
        amount_to_invoices[net_pay].append(inv_str)

# Add an adjusted statement column
credits_df['Statement'] = ''

adjusted_amount = 0.0
adjusted_invoices = []
left_amount = 0.0
left_count = 0

for i, row in credits_df.iterrows():
    credit_amt = round(float(row['Credit']), 2)
    
    if credit_amt in amount_to_invoices:
        invs = amount_to_invoices[credit_amt][0] # take the first match
        # remove it so we don't match the same invoices twice if there are duplicate amounts? 
        # Optional, but let's just keep it simple for now, or pop it.
        # Let's pop it to handle multiple identical amounts correctly.
        amount_to_invoices[credit_amt].pop(0)
        if len(amount_to_invoices[credit_amt]) == 0:
            del amount_to_invoices[credit_amt]
            
        stmt = f"{credit_amt} - {invs}"
        credits_df.at[i, 'Statement'] = stmt
        
        adjusted_amount += credit_amt
        adjusted_invoices.append(invs)
    else:
        left_amount += credit_amt
        left_count += 1

# Save formatted Excel
output_file = "00761007345220_05122026111150_Updated.xlsx"
credits_df.to_excel(output_file, index=False)

print(f"Updated file saved to {output_file}")

# Summary
print("\n--- SUMMARY ---")
print(f"Total Adjusted Amount: {adjusted_amount:.2f}")
print(f"Total Left Amount: {left_amount:.2f}")
print(f"Invoices Adjusted: {', '.join(adjusted_invoices)}")

with open("summary.txt", "w") as f:
    f.write(f"Total Adjusted Amount: {adjusted_amount:.2f}\n")
    f.write(f"Total Left Amount: {left_amount:.2f}\n")
    f.write(f"Invoices Adjusted: {', '.join(adjusted_invoices)}\n")
