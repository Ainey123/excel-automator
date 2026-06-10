import pdfplumber
import sys

file = "00761007345220_05192026103014.pdf"

with pdfplumber.open(file) as pdf:
    for i, page in enumerate(pdf.pages[:2]):
        print(f"--- PAGE {i} ---")
        # try to extract table
        tables = page.extract_tables()
        if tables:
            print("Found tables:")
            for row in tables[0][:15]:
                print(row)
        else:
            print("No tables found, extracting text:")
            print(page.extract_text()[:1000])
