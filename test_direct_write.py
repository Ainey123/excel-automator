import imaplib
import email
from email.header import decode_header
import openpyxl
import datetime
import json
import os

# Load config
with open('backend/config.json', 'r') as f:
    config = json.load(f)

print("="*60)
print("STEP 1: Testing Gmail connection...")
print(f"  Gmail: {config['gmail_address']}")
print(f"  Excel: {config['excel_file_path']}")
print("="*60)

# Step 1: Connect to Gmail
try:
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(config['gmail_address'], config['app_password'])
    print("  SUCCESS: Connected to Gmail!")
except Exception as e:
    print(f"  FAILED to connect to Gmail: {e}")
    exit()

mail.select("inbox")
since_date = (datetime.date.today() - datetime.timedelta(days=30)).strftime("%d-%b-%Y")
status, messages = mail.search(None, f'(SINCE "{since_date}")')
email_ids = messages[0].split()
print(f"  Found {len(email_ids)} emails in last 30 days")

# Fetch last 10 emails and show their subjects
print("\nLast 10 email subjects:")
fetched = []
for eid in email_ids[-10:]:
    res, msg_data = mail.fetch(eid, "(RFC822)")
    for response_part in msg_data:
        if isinstance(response_part, tuple):
            msg = email.message_from_bytes(response_part[1])
            subj_part = msg.get("Subject", "")
            subject = ""
            if subj_part:
                decoded = decode_header(subj_part)
                for part, enc in decoded:
                    if isinstance(part, bytes):
                        subject += part.decode(enc if enc else "utf-8", errors="ignore")
                    else:
                        subject += str(part)
            from_str = msg.get("From", "")
            body = ""
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type() == "text/plain":
                        payload = part.get_payload(decode=True)
                        if payload:
                            body += payload.decode(part.get_content_charset() or "utf-8", errors="ignore")
            else:
                payload = msg.get_payload(decode=True)
                if payload:
                    body += payload.decode(msg.get_content_charset() or "utf-8", errors="ignore")
            print(f"  - Subject: {subject}")
            fetched.append({"id": eid.decode(), "subject": subject, "from": from_str, "date": msg.get("Date",""), "body": body})
mail.logout()

print("\n" + "="*60)
print("STEP 2: Testing Excel write...")
excel_path = config['excel_file_path']
if not os.path.exists(excel_path):
    print(f"  FAILED: Excel file not found at: {os.path.abspath(excel_path)}")
    exit()

print(f"  SUCCESS: Excel file found!")
wb = openpyxl.load_workbook(excel_path, data_only=False)
print(f"  Sheets: {wb.sheetnames}")

# Write a test row directly to May 2026 sheet
target_sheet = 'May 2026' if 'May 2026' in wb.sheetnames else wb.sheetnames[0]
sheet = wb[target_sheet]
new_row = sheet.max_row + 1
print(f"\n  Writing TEST ROW at row {new_row} in sheet '{target_sheet}'...")

sheet.cell(row=new_row, column=2, value=datetime.date.today().strftime('%d-%b-%y'))
sheet.cell(row=new_row, column=3, value="TEST ENTRY - Gmail Auto Sync Working")
sheet.cell(row=new_row, column=6, value="TEST CLIENT")
sheet.cell(row=new_row, column=12, value="Auto Synced")
sheet.cell(row=new_row, column=42, value="Gmail Auto-Sync")
wb.save(excel_path)
print(f"  SUCCESS! Test row written to Excel at row {new_row}!")

print("\n" + "="*60)
print(f"NOW writing ALL {len(fetched)} real emails to Excel...")
wb2 = openpyxl.load_workbook(excel_path, data_only=False)
sheet2 = wb2[target_sheet]

for em in fetched:
    new_row = sheet2.max_row + 1
    sheet2.cell(row=new_row, column=2, value=datetime.date.today().strftime('%d-%b-%y'))
    sheet2.cell(row=new_row, column=3, value=em['subject'])
    sheet2.cell(row=new_row, column=6, value=em['from'])
    sheet2.cell(row=new_row, column=12, value="Gmail Synced")
    sheet2.cell(row=new_row, column=20, value=em['body'][:100] if em['body'] else "No body")
    sheet2.cell(row=new_row, column=42, value="Gmail Auto-Sync")
    print(f"  Written row {new_row}: {em['subject'][:50]}")

wb2.save(excel_path)
print(f"\nSUCCESS! All emails written to '{target_sheet}' in {excel_path}")
print("="*60)
print("OPEN YOUR EXCEL FILE NOW AND CHECK THE BOTTOM ROWS!")
