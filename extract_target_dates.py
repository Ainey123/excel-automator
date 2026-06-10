import os, sys, pypdf, re

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
pdf_path = os.path.join(base_dir, "00761007345220_05192026103014.pdf")

reader = pypdf.PdfReader(pdf_path)

# Let's extract all lines that contain "Ac Transfer Cr" or "Finance" or have credit entries on the dates we are interested in.
# Date formats in the statement seem to be "DD-MM-YYYY" (e.g. 16-02-2026).
# Let's define the dates we want:
# Jan: 01-01-2026 to 10-01-2026
# Feb: 12-02-2026 to 20-02-2026 and 26-02-2026 to 05-03-2026
# Mar: 18-03-2026 to 25-03-2026

date_patterns = [
    r"0[1-9]-01-2026", r"10-01-2026",
    r"1[2-9]-02-2026", r"20-02-2026",
    r"2[6-9]-02-2026", r"0[1-5]-03-2026",
    r"1[8-9]-03-2026", r"2[0-5]-03-2026"
]

print("=== SEARCHING BANK STATEMENT FOR TRANSACTIONS ON TARGET DATES ===")

for page_idx, page in enumerate(reader.pages, 1):
    text = page.extract_text()
    lines = text.split('\n')
    for line in lines:
        # Check if the line starts with a date pattern
        match = re.search(r"^\d{2}-\d{2}-\d{4}", line)
        if match:
            date_str = match.group(0)
            # Check if it matches our target dates
            is_target_date = False
            for pat in date_patterns:
                if re.match(pat, date_str):
                    is_target_date = True
                    break
            if is_target_date:
                # We want to print lines that are credits (credits are generally positive amounts before the balance)
                # Let's print the line if it has keywords like "Transfer" or "REP" or "MAINT" or "Finance"
                # Or let's print all lines on these target dates so we can manually review them!
                # Since the statement is daily, there are not too many lines per day.
                print(f"Page {page_idx:<3} | {line}")
