import pdfplumber
import pandas as pd
import re
import sys

file_pdf = "00761007345220_05192026103014.pdf"
date_pattern = re.compile(r'^\d{2}-\d{2}-\d{4}')

transactions = []
current_txn = None
previous_balance = None

print("Parsing PDF...")
with pdfplumber.open(file_pdf) as pdf:
    for page in pdf.pages:
        text = page.extract_text()
        if not text: continue
        
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if not line: continue
            
            # Opening balance
            if "Opening Balance" in line and previous_balance is None:
                parts = line.split()
                try:
                    previous_balance = float(parts[-1].replace(',', ''))
                except:
                    pass
                continue
                
            # Check if line starts with date
            if date_pattern.match(line):
                # Finalize previous transaction
                if current_txn:
                    current_txn['Description'] = " ".join(current_txn['Description_lines'])
                    if current_txn['Credit'] > 0:
                        transactions.append(current_txn)
                
                parts = line.split()
                date_val = parts[0]
                
                # Extract balance
                row_balance = None
                try:
                    row_balance = float(parts[-1].replace(',', ''))
                except:
                    pass
                
                credit = 0.0
                if row_balance is not None and previous_balance is not None:
                    diff = round(row_balance - previous_balance, 2)
                    if diff > 0:
                        credit = diff
                    previous_balance = row_balance
                elif row_balance is not None:
                    previous_balance = row_balance
                
                # Assume Cheq/Inst is empty for now or try to extract if there's a middle number
                current_txn = {
                    'Date': date_val,
                    'Description_lines': [" ".join(parts[1:-2]) if len(parts) > 2 else ""],
                    'Cheq/Inst#': '',
                    'Credit': credit
                }
            elif current_txn is not None:
                # Exclude header lines that might appear in the middle of text
                if "Statement Of Account" in line or "From Date:" in line or "Page " in line or "Date Description" in line:
                    continue
                current_txn['Description_lines'].append(line)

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

# Match with FAST ENG
file2 = "FAST ENGINEERING MAR - 26 (3).xlsb"
df2 = pd.read_excel(file2, engine='pyxlsb', header=1)
df2.columns = [str(c).strip() for c in df2.columns]

amount_to_invoices = {}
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
        current_invoices = []
        continue
        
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
        stmt = f"{credit_amt} - Invoices: {invs}"
        credits_df.at[i, 'Statement'] = stmt
        
        adjusted_amount += credit_amt
        adjusted_invoices.append(invs)
    else:
        left_amount += credit_amt

output_file = "00761007345220_05192026103014_Updated.xlsx"

# Use openpyxl
credits_df.to_excel(output_file, index=False, engine='openpyxl')

print(f"Updated file saved to {output_file}")
print("\n--- SUMMARY ---")
print(f"Total Adjusted Amount: {adjusted_amount:.2f}")
print(f"Total Left Amount: {left_amount:.2f}")
print(f"Invoices Adjusted: {', '.join(adjusted_invoices)}")
