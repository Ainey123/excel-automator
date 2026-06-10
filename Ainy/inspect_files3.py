import pandas as pd

file1 = "00761007345220_05122026111150.xlsx"
df1 = pd.read_excel(file1, header=None)

for i, row in df1.iterrows():
    non_nulls = row.dropna().tolist()
    if len(non_nulls) > 3 and isinstance(non_nulls[1], (int, float)) and isinstance(non_nulls[2], (int, float)):
        print(f"Row {i}: {row.tolist()}")

print("\nFinding credit rows...")
for i, row in df1.iterrows():
    # If it's a main transaction row (has date in col 1)
    if pd.notnull(row[1]) and isinstance(row[1], pd.Timestamp):
        # Print the row
        print(f"Row {i}:", row.tolist())
