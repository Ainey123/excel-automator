import os, sys, pypdf

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
pdf_path = os.path.join(base_dir, "00761007345220_05192026103014.pdf")

reader = pypdf.PdfReader(pdf_path)
page = reader.pages[46] # 0-indexed Page 47 is index 46
text = page.extract_text()
print("=== TEXT ON PAGE 47 OF STATEMENT ===")
lines = text.split('\n')
for i, line in enumerate(lines):
    if "119657" in line:
        # print 5 lines before and after
        start = max(0, i-5)
        end = min(len(lines), i+6)
        for j in range(start, end):
            print(f"Line {j}: {lines[j]}")
        break
