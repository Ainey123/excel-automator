import os
import re
import datetime
import email.utils
import win32com.client
import pythoncom
import threading
import time
import subprocess
import urllib.request
import json

# Global lock to prevent multiple concurrent scans
SCAN_LOCK = threading.Lock()
SCAN_TIMEOUT = 300  # 5 minutes max per scan

SHEETS_TO_SEARCH = ['Jan 2026', 'Feb 2026', 'Mar 2026', 'April 2026', 'May 2026', 'June 2026']

def parse_email_date(date_str):
    """Parse email date and return as datetime.date, handling timezones correctly"""
    try:
        # Parse RFC 2822 format email date
        parsed = email.utils.parsedate_to_datetime(date_str)
        # Convert to local timezone to get the correct date
        if parsed.tzinfo is not None:
            # Convert to local time
            local_dt = parsed.astimezone()
        else:
            # If no timezone info, treat as local
            local_dt = parsed
        return local_dt.date()
    except Exception:
        return datetime.date.today()

def get_sheet_name_by_date(email_date):
    """Determine which month sheet based on email date"""
    month_year = email_date.strftime('%b %Y')
    return month_year if month_year in SHEETS_TO_SEARCH else 'June 2026'

def parse_cell_date(cell_val):
    """Convert Excel cell date value (datetime, pywintypes.datetime, or string) to a datetime.date object"""
    if not cell_val:
        return None
    # Check if cell_val has year, month, day attributes
    if hasattr(cell_val, 'year') and hasattr(cell_val, 'month') and hasattr(cell_val, 'day'):
        try:
            return datetime.date(cell_val.year, cell_val.month, cell_val.day)
        except Exception:
            pass
    cell_str = str(cell_val).strip()
    if not cell_str:
        return None
    # Try parsing common formats
    for fmt in ('%d-%b-%y', '%d-%b-%Y', '%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y'):
        try:
            return datetime.datetime.strptime(cell_str, fmt).date()
        except Exception:
            continue
    # ISO format check
    if 'T' in cell_str:
        try:
            date_part = cell_str.split('T')[0]
            return datetime.datetime.strptime(date_part, '%Y-%m-%d').date()
        except Exception:
            pass
    # Regex format check: '2026-05-31 00:00:00+00:00' -> '2026-05-31'
    match = re.match(r'^(\d{4}-\d{2}-\d{2})', cell_str)
    if match:
        try:
            return datetime.datetime.strptime(match.group(1), '%Y-%m-%d').date()
        except Exception:
            pass
    return None

def email_exists_in_workbook(wb, subject, email_date, sender=""):
    """Check if email already exists in ANY sheet (by subject, date, and sender)"""
    try:
        for sheet_name in SHEETS_TO_SEARCH:
            try:
                sheet = wb.Sheets(sheet_name)
            except Exception:
                continue
            
            last_row = sheet.Cells(sheet.Rows.Count, 2).End(-4162).Row
            if last_row < 2:
                continue
            
            for r_idx in range(2, last_row + 1):
                cell_date_val = sheet.Cells(r_idx, 2).Value
                cell_subject = sheet.Cells(r_idx, 3).Value
                
                if cell_date_val and cell_subject:
                    cell_date = parse_cell_date(cell_date_val)
                    if cell_date == email_date and str(cell_subject).strip().lower() == subject.strip().lower():
                        return True
        return False
    except Exception:
        return False

def email_exists_in_sheet(sheet, subject, email_date):
    """Check if email already exists in the sheet (by subject and date match)"""
    try:
        last_row = sheet.Cells(sheet.Rows.Count, 2).End(-4162).Row
        if last_row < 2:
            return False
        
        for r_idx in range(2, last_row + 1):
            cell_date_val = sheet.Cells(r_idx, 2).Value
            cell_subject = sheet.Cells(r_idx, 3).Value
            
            if cell_date_val and cell_subject:
                cell_date = parse_cell_date(cell_date_val)
                if cell_date == email_date and str(cell_subject).strip().lower() == subject.strip().lower():
                    return True
        return False
    except Exception:
        return False

def get_current_sheet_name():
    """Get current month sheet for backward compatibility"""
    current_month_str = datetime.date.today().strftime('%b %Y')
    return current_month_str if current_month_str in SHEETS_TO_SEARCH else 'June 2026'

def match_and_update_excel(config: dict, emails: list):
    """Update Excel with matched emails - uses lock to prevent concurrent access"""
    
    # Try to acquire lock with timeout
    acquired = SCAN_LOCK.acquire(timeout=SCAN_TIMEOUT)
    if not acquired:
        print("[SCAN BLOCKED] Another scan is already running. Skipping this scan.")
        return []
    
    try:
        return _do_match_and_update_excel(config, emails)
    finally:
        SCAN_LOCK.release()

def _do_match_and_update_google_sheets(config: dict, emails: list):
    google_sheets_url = config.get("google_sheets_url")
    if not google_sheets_url:
        return []
        
    print(f"[GOOGLE SHEETS] Fetching sheet data from web app...")
    try:
        req = urllib.request.Request(google_sheets_url)
        with urllib.request.urlopen(req, timeout=30) as response:
            sheets_data = json.loads(response.read().decode())
    except Exception as e:
        print(f"[GOOGLE SHEETS ERROR] Failed to fetch data: {e}")
        return []
        
    po_pattern = re.compile(r"\b(3\d{5})\b")
    ticket_pattern = re.compile(r"\b(?:Ticket|T)[\s#\-]*(\d{5,})\b", re.IGNORECASE)
    
    proposed_updates = []
    actions_to_send = []
    
    for email_data in emails:
        subject = email_data["subject"]
        body = email_data["body"]
        sender = email_data["from"]
        text_to_search = f"{subject} {body}"
        
        email_date = parse_email_date(email_data["date"])
        email_date_formatted = email_date.strftime('%d-%b-%y')
        target_sheet = get_sheet_name_by_date(email_date)
        
        found_pos = list(set(po_pattern.findall(text_to_search)))
        found_tickets = list(set(ticket_pattern.findall(text_to_search)))
        
        matched_existing = False
        
        # 1. Update existing rows in Google Sheets
        if found_pos or found_tickets:
            for sheet_name in SHEETS_TO_SEARCH:
                rows = sheets_data.get(sheet_name)
                if not rows or len(rows) < 2:
                    continue
                    
                for idx, row_data in enumerate(rows):
                    if idx == 0:
                        continue
                    r_idx = idx + 1
                    
                    po_cell_val = row_data[18] if len(row_data) > 18 else None
                    ticket_cell_val = row_data[2] if len(row_data) > 2 else None
                    
                    matched = False
                    match_type = ""
                    match_val = ""
                    
                    if po_cell_val:
                        po_str = str(po_cell_val).strip()
                        for po in found_pos:
                            if po in po_str:
                                matched = True
                                match_type = "PO"
                                match_val = po
                                break
                                
                    if not matched and ticket_cell_val:
                        ticket_str = str(ticket_cell_val).strip()
                        for tk in found_tickets:
                            if tk in ticket_str:
                                matched = True
                                match_type = "Ticket"
                                match_val = tk
                                break
                                
                    if matched:
                        matched_existing = True
                        
                        existing_remarks = row_data[19] if len(row_data) > 19 else ""
                        gmail_remark = f"Auto-Sync ({email_date_formatted}): {subject[:40]}"
                        
                        if gmail_remark in str(existing_remarks):
                            continue
                            
                        subj_lower = subject.lower()
                        proposed_comp_status = ""
                        proposed_app_status = ""
                        proposed_pay_status = ""
                        
                        if "approved" in subj_lower or "approval" in subj_lower:
                            proposed_comp_status = "Approval Received"
                            proposed_app_status = "Approved"
                        elif "paid" in subj_lower or "payment" in subj_lower or "remittance" in subj_lower:
                            proposed_comp_status = "Payment Received"
                            proposed_pay_status = "Received"
                            
                        val_updates = {}
                        if proposed_comp_status:
                            val_updates["12"] = proposed_comp_status
                        if proposed_app_status:
                            val_updates["17"] = proposed_app_status
                        if proposed_pay_status:
                            val_updates["39"] = proposed_pay_status
                            
                        new_remarks = f"{existing_remarks} | {gmail_remark}" if existing_remarks else gmail_remark
                        val_updates["20"] = new_remarks
                        
                        actions_to_send.append({
                            "action": "update_row",
                            "sheet": sheet_name,
                            "row": r_idx,
                            "values": val_updates
                        })
                        
                        proposed_updates.append({
                            "email_date": email_data["date"],
                            "email_subject": subject,
                            "match_type": match_type,
                            "match_value": match_val,
                            "sheet": sheet_name,
                            "row": r_idx,
                            "proposed_complain_status": proposed_comp_status or "Remarks Updated"
                        })
                        
        # 2. No match found - append new row (with duplicate check)
        if not matched_existing:
            exists = False
            for sheet_name in SHEETS_TO_SEARCH:
                rows = sheets_data.get(sheet_name)
                if not rows:
                    continue
                for row_data in rows:
                    if len(row_data) > 2:
                        cell_date_val = row_data[1]
                        cell_subject = row_data[2]
                        
                        cell_date = parse_cell_date(cell_date_val)
                        if cell_date == email_date and str(cell_subject).strip().lower() == subject.strip().lower():
                            exists = True
                            break
                if exists:
                    break
                    
            if exists:
                print(f"[GOOGLE SHEETS DUPLICATE SKIPPED] Subject: {subject}, Date: {email_date_formatted}")
                continue
                
            val_append = {
                "2": email_date_formatted,
                "3": subject,
                "6": sender,
                "20": (body[:150] if body else "No body"),
                "42": "Gmail Auto-Sync"
            }
            
            actions_to_send.append({
                "action": "append_row",
                "sheet": target_sheet,
                "values": val_append
            })
            
            proposed_updates.append({
                "email_date": email_data["date"],
                "email_subject": subject,
                "match_type": "NEW ENTRY",
                "match_value": "Google Sheet",
                "sheet": target_sheet,
                "row": "New",
                "proposed_complain_status": "New Email Logged"
            })
            
    if actions_to_send:
        print(f"[GOOGLE SHEETS] Sending {len(actions_to_send)} updates to Web App...")
        try:
            payload = {"updates": actions_to_send}
            data_bytes = json.dumps(payload).encode('utf-8')
            req = urllib.request.Request(
                google_sheets_url,
                data=data_bytes,
                headers={'Content-Type': 'application/json'}
            )
            with urllib.request.urlopen(req, timeout=30) as response:
                res = json.loads(response.read().decode())
                if res.get("success"):
                    print(f"[GOOGLE SHEETS SUCCESS] Applied updates: {res.get('results')}")
                else:
                    print(f"[GOOGLE SHEETS ERROR] Web App returned failure: {res.get('error')}")
                    return []
        except Exception as e:
            print(f"[GOOGLE SHEETS ERROR] Failed to send updates: {e}")
            return []
            
    return proposed_updates

def _do_match_and_update_excel(config: dict, emails: list):
    """Internal function that does the actual Excel work"""
    google_sheets_url = config.get("google_sheets_url")
    if google_sheets_url:
        return _do_match_and_update_google_sheets(config, emails)
        
    raw_path = config.get("excel_file_path")
    if not os.path.isabs(raw_path):
        # Resolve path relative to the Ainy parent directory
        excel_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), raw_path)
    else:
        excel_path = raw_path

    if not os.path.exists(excel_path):
        print(f"[ERROR] Excel file not found: {excel_path}")
        return []

    if not emails:
        print("[INFO] No emails to process")
        return []

    po_pattern = re.compile(r"\b(3\d{5})\b")
    ticket_pattern = re.compile(r"\b(?:Ticket|T)[\s#\-]*(\d{5,})\b", re.IGNORECASE)

    proposed_updates = []

    # Use win32com - drives REAL Microsoft Excel
    # First, make sure we have a clean Excel environment
    pythoncom.CoInitialize()
    
    # Kill any stuck Excel processes
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'excel.exe'], 
                      capture_output=True, timeout=2)
        time.sleep(1)  # Wait for cleanup
        print("[INFO] Cleaned up any existing Excel processes")
    except Exception:
        pass
    
    excel = None
    wb = None
    
    try:
        # Create a fresh Excel instance
        excel = win32com.client.Dispatch("Excel.Application")
        excel.Visible = False
        excel.DisplayAlerts = False
        
        print(f"[INFO] Opening Excel file: {excel_path}")
        # Open the file
        wb = excel.Workbooks.Open(excel_path, ReadOnly=False)
        print("[INFO] Excel file opened successfully")

        for email_data in emails:
            subject = email_data["subject"]
            body = email_data["body"]
            sender = email_data["from"]
            text_to_search = f"{subject} {body}"

            # Parse email date to determine correct month sheet
            email_date = parse_email_date(email_data["date"])
            email_date_formatted = email_date.strftime('%d-%b-%y')
            target_sheet = get_sheet_name_by_date(email_date)

            found_pos = list(set(po_pattern.findall(text_to_search)))
            found_tickets = list(set(ticket_pattern.findall(text_to_search)))

            matched_existing = False

            # 1. Try to update existing rows by PO or Ticket match
            if found_pos or found_tickets:
                for sheet_name in SHEETS_TO_SEARCH:
                    try:
                        sheet = wb.Sheets(sheet_name)
                    except Exception:
                        continue

                    # Find last used row
                    try:
                        last_row = sheet.Cells(sheet.Rows.Count, 3).End(-4162).Row
                    except Exception:
                        last_row = 1
                        
                    if last_row < 2:
                        continue

                    for r_idx in range(2, last_row + 1):
                        try:
                            po_cell_val = sheet.Cells(r_idx, 19).Value
                            ticket_cell_val = sheet.Cells(r_idx, 3).Value
                        except Exception:
                            continue

                        matched = False
                        match_type = ""
                        match_val = ""

                        if po_cell_val:
                            po_str = str(po_cell_val).strip()
                            for po in found_pos:
                                if po in po_str:
                                    matched = True
                                    match_type = "PO"
                                    match_val = po
                                    break

                        if not matched and ticket_cell_val:
                            ticket_str = str(ticket_cell_val).strip()
                            for tk in found_tickets:
                                if tk in ticket_str:
                                    matched = True
                                    match_type = "Ticket"
                                    match_val = tk
                                    break

                        if matched:
                            matched_existing = True
                            
                            existing = ""
                            try:
                                existing = sheet.Cells(r_idx, 20).Value or ""
                            except Exception:
                                pass
                            
                            gmail_remark = f"Auto-Sync ({email_date_formatted}): {subject[:40]}"
                            if gmail_remark in str(existing):
                                print(f"[DUPLICATE REMARK SKIPPED] Row {r_idx} in sheet '{sheet_name}' already updated for email: '{subject[:40]}'")
                                continue
                                
                            subj_lower = subject.lower()
                            proposed_comp_status = ""
                            proposed_app_status = ""
                            proposed_pay_status = ""

                            if "approved" in subj_lower or "approval" in subj_lower:
                                proposed_comp_status = "Approval Received"
                                proposed_app_status = "Approved"
                            elif "paid" in subj_lower or "payment" in subj_lower or "remittance" in subj_lower:
                                proposed_comp_status = "Payment Received"
                                proposed_pay_status = "Received"

                            try:
                                if proposed_comp_status:
                                    sheet.Cells(r_idx, 12).Value = proposed_comp_status
                                if proposed_app_status:
                                    sheet.Cells(r_idx, 17).Value = proposed_app_status
                                if proposed_pay_status:
                                    sheet.Cells(r_idx, 39).Value = proposed_pay_status

                                sheet.Cells(r_idx, 20).Value = f"{existing} | {gmail_remark}" if existing else gmail_remark
                            except Exception as e:
                                print(f"Error updating existing row: {e}")
                                continue

                            proposed_updates.append({
                                "email_date": email_data["date"],
                                "email_subject": subject,
                                "match_type": match_type,
                                "match_value": match_val,
                                "sheet": sheet_name,
                                "row": r_idx,
                                "proposed_complain_status": proposed_comp_status or "Remarks Updated"
                            })

            # 2. No match found - log new email as new row (with duplicate check)
            if not matched_existing:
                # CHECK FOR DUPLICATES ACROSS ALL SHEETS
                if email_exists_in_workbook(wb, subject, email_date, sender):
                    print(f"[DUPLICATE SKIPPED] Subject: {subject}, Date: {email_date_formatted}")
                    continue
                
                try:
                    sheet = wb.Sheets(target_sheet)
                    
                    try:
                        last_row = sheet.Cells(sheet.Rows.Count, 2).End(-4162).Row
                    except Exception:
                        last_row = 1
                        
                    new_row = last_row + 1

                    sheet.Cells(new_row, 2).Value = email_date_formatted
                    sheet.Cells(new_row, 3).Value = subject
                    sheet.Cells(new_row, 6).Value = sender
                    sheet.Cells(new_row, 20).Value = (body[:150] if body else "No body")
                    sheet.Cells(new_row, 42).Value = "Gmail Auto-Sync"

                    print(f"[NEW ENTRY ADDED] Row {new_row}: {subject} ({email_date_formatted})")

                    proposed_updates.append({
                        "email_date": email_data["date"],
                        "email_subject": subject,
                        "match_type": "NEW ENTRY",
                        "match_value": f"Row {new_row}",
                        "sheet": target_sheet,
                        "row": new_row,
                        "proposed_complain_status": "New Email Logged"
                    })
                except Exception as e:
                    print(f"Error appending new row: {e}")

        if proposed_updates:
            try:
                wb.Save()
                print(f"[EXCEL SAVED] {len(proposed_updates)} updates written")
            except Exception as e:
                print(f"Error saving workbook: {e}")

        return proposed_updates

    except Exception as e:
        print(f"[CRITICAL ERROR in scan] {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return []
        
    finally:
        # Cleanup
        try:
            if wb:
                wb.Close(False)
        except Exception:
            pass
        try:
            if excel:
                excel.Quit()
        except Exception:
            pass
        try:
            pythoncom.CoUninitialize()
        except Exception:
            pass
