import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

# Search terms from the screenshot:
# PO: 362111
# Ticket/Subject: 140335, 141611
# Branches: "Sheikhupura Road Gujranwala", "Rail Bazar"
# Amounts: 98235, 36250

search_terms = ["362111", "140335", "141611", "98235", "36250", "RAIL BAZAR", "SHEIKHUPURA ROAD"]

sheets_info = [
    {"filename": "Customer Complaints & Payment Status 2026 jan.csv",         "name": "January (Regular)", "header_idx": 0},
    {"filename": "Customer_Complaints___Payment_Status_2026freshJanuary.csv", "name": "January (Fresh)",   "header_idx": 0},
    {"filename": "Customer Complaints & Payment Status 2026 feb.csv",         "name": "February",          "header_idx": 0},
    {"filename": "Customer Complaints & Payment Status 2026 ainy_updatedmarch.csv", "name": "March",       "header_idx": 12},
]

print("=== SEARCHING FOR SCREENSHOT PO / TICKET / BRANCH DETAILS IN MONTHLY CSVs ===")

found = False
for s in sheets_info:
    filepath = os.path.join(base_dir, s["filename"])
    if not os.path.exists(filepath): continue
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        rows = list(csv.reader(f))

    header = [c.replace('\ufeff','').strip() for c in rows[s["header_idx"]]]
    
    for row_no, row in enumerate(rows[s["header_idx"]+1:], start=s["header_idx"]+2):
        row_str = " | ".join(row).upper()
        for term in search_terms:
            if term.upper() in row_str:
                found = True
                print(f"\nMatch found in sheet: {s['name']} (Row {row_no})")
                print(f"  Matched term: {term}")
                print(f"  Row content: {row_str[:200]}...")

if not found:
    print("\nNo matching records found in January, February, or March sheets for these terms!")
