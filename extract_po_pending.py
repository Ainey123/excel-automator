import csv
import os
import glob

months = [
    ("JANUARY", "Customer_Complaints___Payment_Status_2026freshJanuary.csv"),
    ("FEBRUARY", "Customer Complaints & Payment Status 2026 feb.csv"),
    ("MARCH", "Customer Complaints & Payment Status 2026 ainy_updatedmarch.csv"),
    ("APRIL", "Customer Complaints & Payment Status 2026 ainy_updatedApril.csv")
]

output_file = "PO_pending.csv"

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
            
        complain_status_idx = find_idx("COMPLAIN STATUS")
        
        print(f"Indices for {month_name}: Complain Status={complain_status_idx}")
        
        for row in reader:
            if not row or not any(row):
                continue
                
            if len(row) <= complain_status_idx:
                continue
                
            complain_status = row[complain_status_idx].strip().lower()
            
            if "po pending" in complain_status or "invoice ready but po pending" in complain_status:
                # Append row, padding if necessary
                padded_row = row + [""] * max(0, len(master_header) - len(row))
                padded_row = padded_row[:len(master_header)]
                all_rows.append(padded_row)

with open(output_file, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerows(all_rows)

print(f"Successfully generated {output_file}")