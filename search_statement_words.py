import os, sys, pypdf

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
pdf_path = os.path.join(base_dir, "00761007345220_05192026103014.pdf")

search_words = ["FES", "BAL-", "FAST ENGINEERING", "1228", "1335", "1184", "1195", "1197", "877"]

print("=== DETAILED STATEMENT SEARCH FOR WORDS ===")
reader = pypdf.PdfReader(pdf_path)

for page_idx, page in enumerate(reader.pages, 1):
    text = page.extract_text()
    for word in search_words:
        if word in text:
            print(f"\nFound '{word}' on Page {page_idx}!")
            lines = text.split('\n')
            for line in lines:
                if word in line:
                    print(f"  Line: {line[:200]}")
