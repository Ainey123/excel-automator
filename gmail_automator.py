import os
import json
import re
import csv
import imaplib
import email
from email.header import decode_header
import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.parse
import openpyxl

CONFIG_FILE = "config.json"
PORT = 8050

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "gmail_address": "",
        "app_password": "",
        "excel_file_path": "Customer Complaints & Payment Status 2026 ainy14.xlsx",
        "search_query": "subject:(PO OR \"Purchase Order\" OR payment OR invoice)",
        "last_sync_days": 30
    }

def save_config(config):
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2)

def fetch_gmail_emails(config):
    email_addr = config.get("gmail_address")
    password = config.get("app_password")
    days_limit = int(config.get("last_sync_days", 30))
    search_q = config.get("search_query", "")

    if not email_addr or not password:
        raise ValueError("Gmail address and App Password must be configured.")

    print(f"Connecting to Gmail for {email_addr}...")
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    try:
        mail.login(email_addr, password)
    except Exception as e:
        raise ValueError(f"Gmail Login failed: {e}. Please verify your email and App Password.")

    mail.select("inbox")
    
    # Calculate date limit
    since_date = (datetime.date.today() - datetime.timedelta(days=days_limit)).strftime("%d-%b-%Y")
    # We search by SINCE date to keep searches fast
    imap_query = f'(SINCE "{since_date}")'
    
    status, messages = mail.search(None, imap_query)
    if status != "OK":
        mail.logout()
        return []

    email_ids = messages[0].split()
    print(f"Found {len(email_ids)} emails in the last {days_limit} days.")
    
    fetched = []
    # Fetch last 100 emails to keep the scan performant
    for eid in email_ids[-100:]:
        try:
            res, msg_data = mail.fetch(eid, "(RFC822)")
            if res != "OK":
                continue
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    
                    # Subject decode
                    subj_part = msg.get("Subject", "")
                    subject = ""
                    if subj_part:
                        decoded = decode_header(subj_part)
                        for part, enc in decoded:
                            if isinstance(part, bytes):
                                subject += part.decode(enc if enc else "utf-8", errors="ignore")
                            else:
                                subject += str(part)
                    
                    # Sender decode
                    from_str = msg.get("From", "")
                    
                    # Date decode
                    date_str = msg.get("Date", "")
                    
                    # Body decode
                    body = ""
                    if msg.is_multipart():
                        for part in msg.walk():
                            content_type = part.get_content_type()
                            content_disposition = str(part.get("Content-Disposition"))
                            if content_type == "text/plain" and "attachment" not in content_disposition:
                                payload = part.get_payload(decode=True)
                                if payload:
                                    body += payload.decode(part.get_content_charset() or "utf-8", errors="ignore")
                    else:
                        payload = msg.get_payload(decode=True)
                        if payload:
                            body += payload.decode(msg.get_content_charset() or "utf-8", errors="ignore")
                    
                    fetched.append({
                        "id": eid.decode(),
                        "subject": subject,
                        "from": from_str,
                        "date": date_str,
                        "body": body
                    })
        except Exception as e:
            print(f"Error fetching email ID {eid}: {e}")
            
    mail.logout()
    return fetched

def match_emails_with_excel(config, emails):
    excel_path = config.get("excel_file_path")
    if not os.path.exists(excel_path):
        raise FileNotFoundError(f"Excel file not found at: {os.path.abspath(excel_path)}")

    wb = openpyxl.load_workbook(excel_path, data_only=True)
    
    # We look for 6-digit PO numbers starting with 3 (e.g. 359404, 362112)
    po_pattern = re.compile(r"\b(3\d{5})\b")
    
    proposed_updates = []
    sheets_to_search = ['Jan 2026', 'Feb 2026', 'Mar 2026', 'April 2026', 'May 2026']

    for email_data in emails:
        text_to_search = email_data["subject"] + " " + email_data["body"]
        po_candidates = po_pattern.findall(text_to_search)
        if not po_candidates:
            continue
        
        # Unique candidates
        po_candidates = list(set(po_candidates))
        
        for po in po_candidates:
            for sheet_name in sheets_to_search:
                if sheet_name not in wb.sheetnames:
                    continue
                sheet = wb[sheet_name]
                
                # Check row by row in Column 19 (P.O NUMBER)
                # Col 19 is Column S
                for r_idx in range(1, sheet.max_row + 1):
                    cell_val = sheet.cell(row=r_idx, column=19).value
                    if cell_val is not None:
                        cell_str = str(cell_val).strip()
                        if po in cell_str:
                            # Match found!
                            # Extract details
                            branch = sheet.cell(row=r_idx, column=7).value or ""
                            client = sheet.cell(row=r_idx, column=6).value or ""
                            ticket = sheet.cell(row=r_idx, column=3).value or ""
                            status = sheet.cell(row=r_idx, column=12).value or ""
                            invoice_num = sheet.cell(row=r_idx, column=26).value or ""
                            
                            # Decide on proposed status
                            subj_lower = email_data["subject"].lower()
                            proposed_comp_status = status
                            proposed_app_status = ""
                            proposed_pay_status = ""
                            
                            if "approved" in subj_lower or "approval" in subj_lower:
                                proposed_comp_status = "Approval Received"
                                proposed_app_status = "Approved"
                            elif "paid" in subj_lower or "payment" in subj_lower or "remittance" in subj_lower:
                                proposed_comp_status = "Payment Received"
                                proposed_pay_status = "Received"
                            
                            proposed_updates.append({
                                "email_id": email_data["id"],
                                "email_subject": email_data["subject"],
                                "email_sender": email_data["from"],
                                "email_date": email_data["date"],
                                "po_number": po,
                                "sheet": sheet_name,
                                "row": r_idx,
                                "client": str(client).strip(),
                                "branch": str(branch).strip(),
                                "ticket": str(ticket).strip(),
                                "invoice_num": str(invoice_num).strip(),
                                "current_complain_status": str(status).strip(),
                                "proposed_complain_status": proposed_comp_status,
                                "proposed_approval_status": proposed_app_status,
                                "proposed_payment_status": proposed_pay_status
                            })
    return proposed_updates

def apply_excel_updates(config, updates_list):
    excel_path = config.get("excel_file_path")
    if not os.path.exists(excel_path):
        raise FileNotFoundError(f"Excel file not found at: {os.path.abspath(excel_path)}")

    # Load with data_only=False to protect and preserve existing formulas!
    wb = openpyxl.load_workbook(excel_path, data_only=False)
    
    updated_count = 0
    for upd in updates_list:
        sheet_name = upd["sheet"]
        row_idx = int(upd["row"])
        
        if sheet_name not in wb.sheetnames:
            continue
        sheet = wb[sheet_name]
        
        # Column 12: COMPLAIN STATUS
        if upd.get("proposed_complain_status"):
            sheet.cell(row=row_idx, column=12, value=upd["proposed_complain_status"])
            
        # Column 17: APPROVAL STATUS
        if upd.get("proposed_approval_status"):
            sheet.cell(row=row_idx, column=17, value=upd["proposed_approval_status"])
            
        # Column 39: PAYMENT STATUS
        if upd.get("proposed_payment_status"):
            sheet.cell(row=row_idx, column=39, value=upd["proposed_payment_status"])
            
        # Column 20: REMARKS (append info about Gmail sync)
        existing_remarks = sheet.cell(row=row_idx, column=20).value or ""
        gmail_remark = f"Sync'd via Gmail: {upd['email_subject'][:30]} on {datetime.date.today().strftime('%Y-%m-%d')}"
        if existing_remarks:
            sheet.cell(row=row_idx, column=20, value=f"{existing_remarks} | {gmail_remark}")
        else:
            sheet.cell(row=row_idx, column=20, value=gmail_remark)
            
        updated_count += 1
        
    wb.save(excel_path)
    return updated_count

class AutomatorHTTPHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Override to suppress console logging spam
        pass

    def do_GET(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        
        if path == "/" or path == "/index.html":
            self.serve_static_file("static/index.html", "text/html")
        elif path == "/style.css":
            self.serve_static_file("static/style.css", "text/css")
        elif path == "/app.js":
            self.serve_static_file("static/app.js", "application/javascript")
        elif path == "/api/settings":
            config = load_config()
            # Don't return the raw password for safety, return placeholder if set
            safe_config = config.copy()
            if safe_config.get("app_password"):
                safe_config["app_password"] = "********"
            self.send_json_response(safe_config)
        elif path == "/api/scan":
            try:
                config = load_config()
                emails = fetch_gmail_emails(config)
                matches = match_emails_with_excel(config, emails)
                self.send_json_response({"success": True, "matches": matches})
            except Exception as e:
                self.send_json_response({"success": False, "error": str(e)}, status=500)
        else:
            self.send_error(404, "File Not Found")

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Max-Age", "86400")
        self.end_headers()

    def do_POST(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length).decode('utf-8')
        
        if path == "/api/settings":
            try:
                new_settings = json.loads(post_data)
                current_config = load_config()
                # If they didn't modify the password field, keep the original
                if new_settings.get("app_password") == "********":
                    new_settings["app_password"] = current_config.get("app_password", "")
                
                # Check excel path
                excel_path = new_settings.get("excel_file_path", "")
                if not os.path.exists(excel_path):
                    self.send_json_response({"success": False, "error": f"Excel file '{excel_path}' does not exist locally."}, status=400)
                    return
                    
                save_config(new_settings)
                self.send_json_response({"success": True})
            except Exception as e:
                self.send_json_response({"success": False, "error": str(e)}, status=400)
                
        elif path == "/api/scan":
            try:
                config = load_config()
                # Fetch
                emails = fetch_gmail_emails(config)
                # Match
                matches = match_emails_with_excel(config, emails)
                self.send_json_response({"success": True, "matches": matches})
            except Exception as e:
                self.send_json_response({"success": False, "error": str(e)}, status=500)
                
        elif path == "/api/approve":
            try:
                config = load_config()
                data = json.loads(post_data)
                updates = data.get("updates", [])
                
                if not updates:
                    self.send_json_response({"success": False, "error": "No updates provided."}, status=400)
                    return
                    
                updated_count = apply_excel_updates(config, updates)
                self.send_json_response({"success": True, "updated_count": updated_count})
            except Exception as e:
                self.send_json_response({"success": False, "error": str(e)}, status=500)
        else:
            self.send_error(404, "Not Found")

    def serve_static_file(self, filepath, content_type):
        if not os.path.exists(filepath):
            self.send_error(404, "File Not Found")
            return
        
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        
        with open(filepath, 'rb') as f:
            self.wfile.write(f.read())
            return
        
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.end_headers()
        
        with open(filepath, 'rb') as f:
            self.wfile.write(f.read())

    def send_json_response(self, data, status=200):
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))

def run_server():
    server_address = ('', PORT)
    httpd = HTTPServer(server_address, AutomatorHTTPHandler)
    print(f"Gmail-Excel Automator running at http://localhost:{PORT}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("Stopping server...")
        httpd.server_close()

if __name__ == "__main__":
    # Create static directory if it doesn't exist
    os.makedirs("static", exist_ok=True)
    run_server()
