import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

sheets_info = [
    {"filename": "Customer Complaints & Payment Status 2026 jan.csv",         "name": "January (Regular)", "header_idx": 0},
    {"filename": "Customer_Complaints___Payment_Status_2026freshJanuary.csv", "name": "January (Fresh)",   "header_idx": 0},
    {"filename": "Customer Complaints & Payment Status 2026 feb.csv",         "name": "February",          "header_idx": 0},
    {"filename": "Customer Complaints & Payment Status 2026 ainy_updatedmarch.csv", "name": "March",       "header_idx": 12},
]

print("=== SEARCHING MONTHLY CSVs FOR PO 359404 REMAINING JOBS ===")
search_terms = ["KOTLI LOHARAN", "SATELLITE TOWN", "SATELITE TOWN", "URDU BAZAR", "17200", "12500", "17500"]

for s in sheets_info:
    filepath = os.path.join(base_dir, s["filename"])
    if not os.path.exists(filepath): continue
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        rows = list(csv.reader(f))

    for row_no, r in enumerate(rows[s["header_idx"]+1:], start=s["header_idx"]+2):
        row_str = " | ".join(r).upper()
        for term in search_terms:
            if term.upper() in row_str:
                # Filter to check if it matches the amount or general context
                if any(amt in row_str for amt in ["17,200", "12,500", "17,500"]):
                    print(f"Match in {s['name']} | Row {row_no} | Term: {term}")
                    print(f"  {row_str[:250]}")
                    break
