import os, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

try:
    import pypdf
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "pypdf"])
    import pypdf

pdf_files = ["00761007345220_05122026111150.pdf", "00761007345220_05192026103014.pdf"]

for pdf_name in pdf_files:
    pdf_path = os.path.join(base_dir, pdf_name)
    if not os.path.exists(pdf_path):
        print(f"{pdf_name} does not exist.")
        continue
    print(f"\n=== INSPECTING PDF: {pdf_name} ===")
    try:
        reader = pypdf.PdfReader(pdf_path)
        print(f"Number of pages: {len(reader.pages)}")
        # Check first page text
        text = reader.pages[0].extract_text()
        print("First 500 chars of text:")
        print(text[:500])
    except Exception as e:
        print(f"Error reading {pdf_name}: {e}")
