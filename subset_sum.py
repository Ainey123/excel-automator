import pandas as pd
import numpy as np

file2 = "FAST ENGINEERING MAR - 26 (3).xlsb"
df2 = pd.read_excel(file2, engine='pyxlsb', header=1)
df2.columns = [str(c).strip() for c in df2.columns]

amounts = []
inv_map = {}
for i, row in df2.iterrows():
    net_pay = row.get('Sum of Net Payment')
    if pd.notnull(net_pay):
        amt = int(round(float(net_pay) * 100))
        amounts.append(amt)
        if amt not in inv_map:
            inv_map[amt] = []
        inv_map[amt].append(row.get('Invoice Number'))

targets = [int(round(c * 100)) for c in [81461.35, 70223.0, 439329.03, 74572.09, 1.0, 558951.23, 148399.53]]

# Dynamic programming for subset sum
dp = {0: []}
for amt in amounts:
    new_dp = dict(dp)
    for k, v in dp.items():
        if k + amt <= max(targets):
            new_dp[k + amt] = v + [amt]
    dp = new_dp

for t in targets:
    if t in dp:
        print(f"Match for {t/100}: {[x/100 for x in dp[t]]}")
    else:
        print(f"No match for {t/100}")
