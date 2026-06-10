import os, sys, pypdf, re

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
pdf_path = os.path.join(base_dir, "00761007345220_05192026103014.pdf")

reader = pypdf.PdfReader(pdf_path)

# Let's check dates: 30-03-2026 to 05-04-2026
date_patterns = [
    r"3[0-1]-03-2026",
    r"0[1-9]-04-2026"
]

print("=== SEARCHING BANK STATEMENT FOR MARCH 30 TO APRIL 9 ===")

for page_idx, page in enumerate(reader.pages, 1):
    text = page.extract_text()
    lines = text.split('\n')
    for line in lines:
        match = re.search(r"^\d{2}-\d{2}-\d{4}", line)
        if match:
            date_str = match.group(0)
            is_target_date = False
            for pat in date_patterns:
                if re.match(pat, date_str):
                    is_target_date = True
                    break
            if is_target_date:
                print(f"Page {page_idx:<3} | {line}")
