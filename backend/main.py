from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json
import os
import sys
import imaplib
import email
from email.header import decode_header
import datetime
import asyncio
from contextlib import asynccontextmanager

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from backend.excel_manager import match_and_update_excel
except ImportError as e:
    print(f"WARNING: Could not import excel_manager: {e}")
    print("Excel update functionality will be unavailable")
    match_and_update_excel = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start the background task - don't wait for it to complete
    try:
        task = asyncio.create_task(auto_scan_loop())
        yield
        # Cancel the background task on shutdown
        task.cancel()
    except Exception as e:
        print(f"Warning: Background task failed to start: {e}")
        yield

app = FastAPI(title="Email to Excel Automator", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "Backend is running"}

CONFIG_FILE = "backend/config.json"

class Settings(BaseModel):
    gmail_address: str
    app_password: str
    excel_file_path: str = ""
    google_sheets_url: str = ""
    search_query: str = ""
    last_sync_days: int = 30

def load_config() -> dict:
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "gmail_address": "",
        "app_password": "",
        "excel_file_path": "Customer Complaints & Payment Status 2026 ainy_updated.xlsx",
        "google_sheets_url": "",
        "search_query": "",
        "last_sync_days": 30
    }

def save_config(config: dict):
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2)

@app.get("/api/settings")
def get_settings():
    config = load_config()
    safe_config = config.copy()
    if safe_config.get("app_password"):
        safe_config["app_password"] = "********"
    return safe_config

@app.post("/api/settings")
def update_settings(settings: Settings):
    current_config = load_config()
    new_config = settings.model_dump()
    if new_config["app_password"] == "********":
        new_config["app_password"] = current_config.get("app_password", "")
    
    raw_path = new_config.get("excel_file_path", "")
    google_url = new_config.get("google_sheets_url", "")
    
    if not raw_path and not google_url:
        raise HTTPException(status_code=400, detail="Either Excel File Path or Google Sheets URL must be provided.")
        
    if raw_path:
        if not os.path.isabs(raw_path):
            check_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), raw_path)
        else:
            check_path = raw_path

        # Fast non-blocking file check (don't wait if file is locked by Excel)
        try:
            os.stat(check_path)
        except FileNotFoundError:
            # If Google Sheets is set, we don't require the local excel file to exist
            if not google_url:
                raise HTTPException(status_code=400, detail=f"Excel file '{raw_path}' does not exist locally.")
        except Exception:
            pass
    
    save_config(new_config)
    return {"success": True}

def fetch_gmail_emails(config: dict):
    email_addr = config.get("gmail_address")
    password = config.get("app_password")
    days_limit = int(config.get("last_sync_days", 30))
    search_q = config.get("search_query", "")

    if not email_addr or not password:
        raise ValueError("Gmail address and App Password must be configured.")

    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(email_addr, password)
    except Exception as e:
        raise ValueError(f"Gmail Login failed: {e}. Please verify your email and App Password.")

    mail.select("inbox")
    
    # Build IMAP search: fetch ALL emails from the last 'days_limit' days
    # Note: We do NOT use the search_query field for IMAP because Gmail's
    # IMAP server only accepts simple IMAP criteria (SINCE, SUBJECT, FROM, etc.)
    # and cannot parse Gmail-web-search syntax like "subject:(PO OR payment)".
    # Instead, we fetch all recent emails here, and let excel_manager.py's
    # PO/ticket pattern-matching logic filter for relevant ones.
    since_date = (datetime.date.today() - datetime.timedelta(days=days_limit)).strftime("%d-%b-%Y")
    imap_query = f'(SINCE "{since_date}")'
    print(f"[GMAIL] Searching with: {imap_query}")
    status, messages = mail.search(None, imap_query)
    if status != "OK" or not messages or not messages[0]:
        mail.logout()
        return []

    email_ids = messages[0].split()
    # If no IDs, return empty list
    if not email_ids:
        mail.logout()
        return []

    fetched = []
    # Fetch last 50 emails (or fewer if less)
    for eid in email_ids[-50:]:
        try:
            res, msg_data = mail.fetch(eid, "(RFC822)")
            if res != "OK":
                continue
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    # Parse subject with proper decoding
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
                    date_str = msg.get("Date", "")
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

async def auto_scan_loop():
    # Wait before first scan
    await asyncio.sleep(10)
    
    while True:
        try:
            if match_and_update_excel is None:
                await asyncio.sleep(3600)
                continue
            config = load_config()
            excel_configured = False
            raw_path = config.get("excel_file_path", "")
            if raw_path:
                if not os.path.isabs(raw_path):
                    check_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), raw_path)
                else:
                    check_path = raw_path
                excel_configured = os.path.exists(check_path)
                
            has_sheets = bool(config.get("google_sheets_url"))

            if config.get("gmail_address") and config.get("app_password") and (excel_configured or has_sheets):
                emails = fetch_gmail_emails(config)
                match_and_update_excel(config, emails)
                print(f"[{datetime.datetime.now()}] Auto-scan completed successfully.")
        except Exception as e:
            print(f"[{datetime.datetime.now()}] Auto-scan error: {e}")
            
        # Wait for 1 hour (3600 seconds) before scanning again
        await asyncio.sleep(3600)

@app.get("/api/scan")
@app.post("/api/scan")
def scan_inbox():
    """Scan inbox and return results with summary"""
    try:
        if match_and_update_excel is None:
            raise HTTPException(status_code=500, detail="Excel manager not available. Check dependencies.")
        
        config = load_config()
        
        # Validate config
        if not config.get("gmail_address") or not config.get("app_password"):
            raise HTTPException(status_code=400, detail="Gmail address and password not configured. Go to Settings.")
        
        if not config.get("excel_file_path") and not config.get("google_sheets_url"):
            raise HTTPException(status_code=400, detail="Excel file path or Google Sheets URL not configured. Go to Settings.")
        
        print("[SCAN] Starting inbox scan...")
        emails = fetch_gmail_emails(config)
        print(f"[SCAN] Fetched {len(emails)} emails from Gmail")
        
        updates = match_and_update_excel(config, emails)
        print(f"[SCAN] Processed {len(updates)} updates")
        
        if not updates:
            return {
                "success": True, 
                "updates": [],
                "message": "Scan complete. No new matches found."
            }
        
        return {
            "success": True,
            "updates": updates,
            "message": f"Scan complete! Found {len(updates)} email(s) to process."
        }
    except HTTPException as e:
        print(f"[SCAN ERROR] {e.detail}")
        raise
    except Exception as e:
        print(f"[SCAN ERROR] {str(e)}")
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")
