
import httpx
import requests
from datetime import datetime, date

# url = "https://authorizations.bcbsm.com/docs/procedure-codes-that-require-prior-auth.pdf"
url = "https://www.bcbsm.com/amslibs/content/dam/public/consumer/faqs/priorauth-medical-drug-list.pdf"


with httpx.Client(follow_redirects=True) as client:
    r = client.head(url)

print("PDF Last-Modified:", r.headers.get("last-modified"))
print("ETag:", r.headers.get("etag"))
print("Content-Length:", r.headers.get("content-length"))


Flow_URL = f"https://defaultd3523db7f84a4a24a815cd4ba4691c.9c.environment.api.powerplatform.com:443/powerautomate/automations/direct/workflows/080ab03e9f634941b686f0c421868a21/triggers/manual/paths/invoke?api-version=1&sp=%2Ftriggers%2Fmanual%2Frun&sv=1.0&sig=95ykpMXqMfZ1KPjCm-L-VLq1xC5qUk8lkReZ2FcmOHc"
payload = {
    "to": "slade1@hfhs.org",
    "subject": "Working automation flow",
    "body": f"\n The pdf link is \n {url}\n and it was last modified on {r.headers.get('last-modified')} ",
    "priority": "low"
}


dt = datetime.strptime(r.headers.get('last-modified'), "%a, %d %b %Y %H:%M:%S GMT")
header_date = dt.date()

if header_date == date.today():
    response = requests.post(
    Flow_URL,json=payload,headers={"Content-Type": "application/json"},verify=False)
    print(response.status_code, response.text)
else:
    print(f"The file was generated on {header_date} and it is not as today's date {date.today()} so hence file was not modified and there no email/notification was send")


