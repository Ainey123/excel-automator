import os, sys, pypdf

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
pdf_path = os.path.join(base_dir, "00761007345220_05192026103014.pdf")

search_numbers = ["132069", "23425", "44979", "231621", "122366", "227251", "119657"]

print("=== DETAILED STATEMENT SEARCH ===")
reader = pypdf.PdfReader(pdf_path)

for page_idx, page in enumerate(reader.pages, 1):
    text = page.extract_text()
    clean_text = text.replace(",", "").replace(" ", "").replace("\n", "")
    for num in search_numbers:
        if num in clean_text:
            print(f"\nFound {num} on Page {page_idx}!")
            # Display matching lines by looking for the number in the original text
            lines = text.split('\n')
            for line in lines:
                if num in line.replace(",", "").replace(" ", ""):
                    print(f"  Line: {line}")
