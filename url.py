
from email.utils import parsedate_to_datetime
from pathlib import Path

import httpx
import requests
from datetime import datetime, date, timedelta  
import pandas as pd
import smtplib
from email.message import EmailMessage
from openpyxl import load_workbook
import csv

# -----------------------------
# Config
# -----------------------------
EXCEL_PATH = r"S:\PFS\TRANSACTION FLOW DEPARTMENT\Reporting & Technology\Auth Tracking\Payor Portal Downloader\All Payer's PDF Links\All Phases PDF URL Links.xlsx"
OUTPUT_CSV = f"payor_pdf_link_status_{date.today().isoformat()}.csv"
RECENT_DAYS = 1


def check_pdf_headers(url):
    with httpx.Client(follow_redirects=True) as client:
        try:
            r = client.head(url)
            if r.status_code in (405, 403): ##HEADE blocked
                r = client.get(url, headers={"Range": "bytes=0-0"})
            return r.status_code, r.headers.get("Last-Modified")
        
        except httpx.RequestError as e:     
            print(f"An error occurred while requesting {url}: {e}")
            return None, None


def send_combined_email(email_alerts: dict[str, list[str]],OUTPUT_CSV: str):
    if not email_alerts:
        print("No alerts to send.")
        return
    # Implementation for sending email
    smtp_server = "smtp.hfhs.org";
    smpt_port = 25
    recipient_email = "slade1@hfhs.org"

    # Combine all alerts into one email body
    sections =[]
    for payor, alerts in email_alerts.items():
        sections.append(f"Payor: {payor}\n" + "\n".join(alerts) + "\n")
    body = "Hi,\n\nAlerts found for the following Payors:\n\n" + "\n".join(sections) + f"\nPlease see attached CSV for details.\n\nAutomated message – please do not reply."
        

    msg = EmailMessage()
    msg["Subject"] = f"PDF Link Alerts - {date.today().isoformat()}"
    msg['From'] = "RevenueCycle@hfhs.org"
    msg['To'] = recipient_email
    msg.set_content(body)
    # Attach the CSV file
    csv_path = Path.cwd() / OUTPUT_CSV
    msg.add_attachment(open(csv_path, "rb").read(), maintype="text", subtype="csv", filename=OUTPUT_CSV)

    with smtplib.SMTP(smtp_server, smpt_port) as server:
        server.send_message(msg)
        
    print(f"Email sent to {recipient_email} with {len(email_alerts)} payors having alerts.\n {OUTPUT_CSV} attached.")

def read_payor_urls_from_excel(excel_path :str) -> dict[str, set[str]]:
    wb = load_workbook(excel_path, data_only=True)
    ws = wb.active  # or wb["SheetName"]

    payor_url_map: dict[str, set[str]] = {}

    for row in ws.iter_rows(min_row=2):  # skip header
        payor = row[0].value
        if not payor:
            continue

        # Initialize set once per payor
        if payor not in payor_url_map:
            payor_url_map[payor] = set()

        for cell in row[1:7]:  # Hardcoded 7 hyperlink columns
            if cell.hyperlink and cell.hyperlink.target: ## check if it contains hyperlink
                payor_url_map[payor].add(cell.hyperlink.target.strip())
            elif isinstance(cell.value, str) and cell.value.startswith("http"): ## cell text starts with http
                payor_url_map[payor].add(cell.value.strip())

    # Convert sets → lists for downstream compatibility
    return {payor: list(urls) for payor, urls in payor_url_map.items()}



def is_recent(last_modified: str| None) -> bool:
    if not last_modified:
        return False

    try:
        dt = parsedate_to_datetime(last_modified).date()
        return (date.today() - dt) <= timedelta(days=RECENT_DAYS)
    except ValueError as e:
        print(f"Error parsing Last-Modified date: {e}")
        return False





def main():
    payor_urls = read_payor_urls_from_excel(EXCEL_PATH)

    for payor, urls in payor_urls.items():
        print(f"{payor}: {len(urls)} unique URLs")     
    
    email_alerts = {}
    

    with open(OUTPUT_CSV, mode='w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(["Payor", "pdf-URL", "Status Code", "Last-Modified"])
        for payor, urls in payor_urls.items():
            for url in urls:
                status_code, last_modified = check_pdf_headers(url)
                
                #Email condition check
                recent = is_recent(last_modified)
                if status_code !=200 or recent:
                    email_alerts.setdefault(payor, []).append( f"- {url}\n  Status: {status_code}\n  Last-Modified: {last_modified}")
                    writer.writerow([payor, url, status_code , last_modified]) ## write to csv

   
    send_combined_email(email_alerts, OUTPUT_CSV)


if __name__ == "__main__":
    main()


