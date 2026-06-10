import os, csv, re, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

print("=== SEARCHING ALL FILES FOR ABDUL / AZIZ ===")
for root, dirs, files in os.walk(base_dir):
    for f in files:
        filepath = os.path.join(root, f)
        if f.endswith('.csv') or f.endswith('.txt') or f.endswith('.py'):
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as file:
                    for line_no, line in enumerate(file, 1):
                        if "abdul" in line.lower() or "aziz" in line.lower():
                            # check if there's an email pattern around it
                            print(f"File: [{f}] | Line {line_no}: {line.strip()[:200]}")
            except Exception as e:
                pass
print("Search complete.")
