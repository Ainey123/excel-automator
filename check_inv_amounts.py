import pandas as pd
file2 = "FAST ENGINEERING MAR - 26 (3).xlsb"
df2 = pd.read_excel(file2, engine='pyxlsb', header=1)
df2.columns = [str(c).strip() for c in df2.columns]

amounts = []
for i, row in df2.iterrows():
    inv_amt = row.get('Sum of Invoice Amount')
    if pd.notnull(inv_amt) and isinstance(inv_amt, (int, float)):
        amounts.append(round(float(inv_amt), 2))

credits = [81461.35, 70223.0, 439329.03, 74572.09, 1.0, 558951.23, 148399.53]

match_credits = [c for c in credits if c in amounts]
print("Matched Credits with Invoice Amount:", match_credits)
