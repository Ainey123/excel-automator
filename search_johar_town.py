import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

print("=== SEARCHING ALL FILES FOR JOHAR TOWN / 112255 / 9,500 ===")
search_terms = ["112255", "Johar Town", "9500", "9,500", "143992"]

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
