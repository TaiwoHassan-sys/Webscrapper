import os, gspread
from dotenv import load_dotenv
load_dotenv()

SHEET_NAME = os.getenv("SHEET_NAME","Content Hub")

_HEADERS = [
 "date","sender_email","subject","category","summary",
 "key_takeaways","links","yt_script_url","linkedin_post",
 "facebook_post","threads_post","x_post","tiktok_script",
 "niche","status","notes","gmail_id"
]

def _open_sheet():
    gc = gspread.service_account(filename="data/service_account.json")
    sh = gc.open(SHEET_NAME)
    try:
        ws = sh.worksheet("Content")
    except gspread.WorksheetNotFound:
        ws = sh.add_worksheet(title="Content", rows="1000", cols=str(len(_HEADERS)))
        ws.update("A1", [_HEADERS])
    return ws

def append_row(row: dict):
    ws = _open_sheet()
    hdrs = ws.row_values(1)
    if hdrs != _HEADERS:
        ws.update("A1", [_HEADERS])
    values = [row.get(k,"") for k in _HEADERS]
    ws.append_row(values, value_input_option="USER_ENTERED")
