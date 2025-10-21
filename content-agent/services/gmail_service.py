import os, base64
from email import message_from_bytes
from bs4 import BeautifulSoup
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

def _get_creds():
    creds = None
    token_path = "data/token.json"
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file("data/credentials.json", SCOPES)
        creds = flow.run_local_server(port=0)
        with open(token_path, "w") as f:
            f.write(creds.to_json())
    return creds

def search_messages(query: str, max_results=20):
    service = build("gmail","v1",credentials=_get_creds())
    results = service.users().messages().list(userId="me", q=query, maxResults=max_results).execute()
    ids = [m["id"] for m in results.get("messages", [])]
    out = []
    for mid in ids:
        m = service.users().messages().get(userId="me", id=mid, format="full").execute()
        headers = {h["name"].lower(): h["value"] for h in m["payload"]["headers"]}
        subject = headers.get("subject","" ).strip()
        sender = headers.get("from","" ).strip()
        date = headers.get("date","" ).strip()
        body_text, html = "", ""

        def walk(part):
            nonlocal body_text, html
            mime = part.get("mimeType","")
            data = part.get("body",{}).get("data")
            if data:
                decoded = base64.urlsafe_b64decode(data.encode("UTF-8"))
                if "text/plain" in mime:
                    body_text += decoded.decode(errors="ignore")
                elif "text/html" in mime:
                    html += decoded.decode(errors="ignore")
            for p in part.get("parts",[]) or []:
                walk(p)

        walk(m["payload"])
        if not body_text and html:
            soup = BeautifulSoup(html, "html5lib")
            body_text = soup.get_text(" ", strip=True)
        links = []
        if html:
            soup = BeautifulSoup(html, "html5lib")
            links = [a.get("href") for a in soup.find_all("a") if a.get("href")]

        out.append({
            "id": mid, "subject": subject, "sender": sender, "date": date,
            "text": " ".join(body_text.split())[:10000],
            "links": list(dict.fromkeys(links))[:10]
        })
    return out
