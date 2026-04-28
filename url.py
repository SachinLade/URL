
import httpx
import requests
from datetime import datetime, date

import smtplib
from email.message import EmailMessage


def check_pdf_headers(url):
    with httpx.Client(follow_redirects=True) as client:
        r = client.head(url)
    return r.headers

def send_notification(flow_url, payload):
    response = requests.post(
        flow_url, json=payload, headers={"Content-Type": "application/json"}, verify=False
    )
    print(response.status_code, response.text)

def send_email(subject:str, body:str):
    # Implementation for sending email
    smtp_server = "smtp.hfhs.org";
    smpt_port = 25
    recipient_email = "slade1@hfhs.org"

    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = "RevenueCycle@hfhs.org"
    msg['To'] = recipient_email
    msg.set_content(body)

    with smtplib.SMTP(smtp_server, smpt_port) as server:
        server.send_message(msg)
        
    print(f"Email sent to {recipient_email} with subject: {subject}")

def main():
    
    url = "https://www.bcbsm.com/amslibs/content/dam/public/consumer/faqs/priorauth-medical-drug-list.pdf"

    headers = check_pdf_headers(url)

    print("PDF Last-Modified:", headers.get("last-modified"))
    print("ETag:", headers.get("etag"))
    print("Content-Length:", headers.get("content-length"))

    Flow_URL = f"https://defaultd3523db7f84a4a24a815cd4ba4691c.9c.environment.api.powerplatform.com:443/powerautomate/automations/direct/workflows/080ab03e9f634941b686f0c421868a21/triggers/manual/paths/invoke?api-version=1&sp=%2Ftriggers%2Fmanual%2Frun&sv=1.0&sig=95ykpMXqMfZ1KPjCm-L-VLq1xC5qUk8lkReZ2FcmOHc"
    payload = {
        "to": "slade1@hfhs.org",
        "subject": "Working automation flow",
        "body": f"Hi, \n\n The pdf link is \n {url}\n and it was last modified on {headers.get('last-modified')} \n\n Thanks \n\n Automated message please do not reply to this email id"
        }

    dt = datetime.strptime(headers.get('last-modified'), "%a, %d %b %Y %H:%M:%S GMT")
    header_date = dt.date()

    if header_date == date.today():
        send_notification(Flow_URL, payload)
        send_email(subject=payload['subject'], body=payload['body'])
    else:
        print(f"The file was generated on {header_date} and it is not as today's date {date.today()} so hence file was not modified and there no email/notification was send")

if __name__ == "__main__":
    main()


