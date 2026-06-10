import pandas as pd
import numpy as np
import datetime
import sys

file1 = "00761007345220_05122026111150.xlsx"
df1 = pd.read_excel(file1, header=None)

d = set()
prev = None

for _,r in df1.head(20).iterrows():
    if pd.notnull(r[4]) and 'Opening Balance' in str(r[4]):
        for v in reversed(r.tolist()):
            if pd.notnull(v) and isinstance(v,(int,float)):
                prev = v
                break
        break

for _,r in df1.iterrows():
    date_val = r[1]
    if pd.notnull(date_val) and isinstance(date_val, (datetime.datetime, pd.Timestamp)):
        rb = None
        for v in reversed(r.tolist()):
            if pd.notnull(v) and isinstance(v,(int,float)):
                rb = v
                break
        if rb is not None and prev is not None:
            if rb < prev:
                d.add(round(prev - rb, 2))
            prev = rb
        elif rb is not None:
            prev = rb

print(sorted(list(d))[:50])
