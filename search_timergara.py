import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

print("=== SEARCHING ALL FILES FOR TIMERGARA / 114780 / 340,000 ===")
search_terms = ["114780", "TIMERGARA", "340000", "340,000", "5791"]

for root, dirs, files in os.walk(base_dir):
    for f in files:
        if f.endswith('.csv') or f.endswith('.txt'):
            filepath = os.path.join(root, f)
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as file:
                    for line_no, line in enumerate(file, 1):
                        row_str = line.upper()
                        for term in search_terms:
                            if term.upper() in row_str:
                                print(f"File: [{f}] | Line {line_no}: {line.strip()[:200]}")
                                break
            except Exception as e:
                pass
