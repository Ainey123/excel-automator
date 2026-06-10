import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

target_invoices = ["FES-BAL-1227", "FES-BAL-1195", "FES-BAL-1197"]

print("=== SEARCHING ALL FILES FOR FES-BAL-1227, FES-BAL-1195, FES-BAL-1197 ===")
for root, dirs, files in os.walk(base_dir):
    for f in files:
        if f.endswith('.csv') or f.endswith('.txt'):
            filepath = os.path.join(root, f)
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as file:
                    for line_no, line in enumerate(file, 1):
                        for inv in target_invoices:
                            if inv in line:
                                print(f"File: [{f}] | Line {line_no}: {line.strip()[:200]}")
            except Exception as e:
                pass
