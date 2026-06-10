import csv
import os
import glob

months = [
    ("JANUARY", "Customer_Complaints___Payment_Status_2026freshJanuary.csv"),
    ("FEBRUARY", "Customer Complaints & Payment Status 2026 feb.csv"),
    ("MARCH", "Customer Complaints & Payment Status 2026 ainy_updatedmarch.csv"),
    ("APRIL", "Customer Complaints & Payment Status 2026 ainy_updatedApril.csv")
]

output_file = "Approval waiting.csv"

all_rows = []
header_written = False
master_header = []

for month_name, file_name in months:
    if not os.path.exists(file_name):
        print(f"File {file_name} not found!")
        continue
        
    with open(file_name, 'r', encoding='utf-8', errors='ignore') as f:
        reader = csv.reader(f)
        try:
            header = next(reader)
        except StopIteration:
            continue
            
        if not header_written:
            master_header = header
            header_written = True
            
        # Add month heading
        month_row = ["" for _ in range(len(master_header))]
        month_row[0] = month_name
        all_rows.append(month_row)
        all_rows.append(header)
        
        # Find indices dynamically
        def find_idx(name_substring):
            for i, col in enumerate(header):
                if name_substring.lower() in col.lower():
                    return i
            return -1
            
        comp_cert_idx = find_idx("COMPLETION CERTIFICATION")
        po_idx = find_idx("P.O NUMBER")
        app_status_idx = find_idx("APPROVAL STATUS")
        
        print(f"Indices for {month_name}: Comp Cert={comp_cert_idx}, PO={po_idx}, App Status={app_status_idx}")
        
        for row in reader:
            if not row or not any(row):
                continue
                
            if len(row) <= comp_cert_idx or len(row) <= po_idx or len(row) <= app_status_idx:
                continue
                
            comp_cert = row[comp_cert_idx].strip().lower()
            po_num = row[po_idx].strip().lower()
            app_status = row[app_status_idx].strip().lower()
            
            if comp_cert == "received":
                if po_num == "n/a" or po_num == "" or app_status == "pending" or "pending" in po_num:
                    # Append row, padding if necessary
                    padded_row = row + [""] * max(0, len(master_header) - len(row))
                    padded_row = padded_row[:len(master_header)]
                    all_rows.append(padded_row)

with open(output_file, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerows(all_rows)

print(f"Successfully generated {output_file}")
