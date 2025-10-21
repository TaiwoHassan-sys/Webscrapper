import os
from dotenv import load_dotenv
from services.gmail_service import search_messages
from services.sheets_service import append_row
from agents.orchestrator import classify_and_summarize, build_platform_outputs

load_dotenv()
QUERY = os.getenv("GMAIL_QUERY","label:Newsletters newer_than:2d")
NICHE = os.getenv("NICHE","{NICHE_PLACEHOLDER}")

# Simple duplicate guard (extend later by reading the sheet)
def already_logged(gmail_id):  
    return False

def main():
    msgs = search_messages(QUERY, max_results=20)
    for m in msgs:
        if already_logged(m["id"]): 
            continue
        meta = classify_and_summarize(m["subject"], m["sender"], m["date"], m["text"], m["links"])
        outs = build_platform_outputs(meta)

        row = {
          "date": m["date"],
          "sender_email": m["sender"],
          "subject": m["subject"],
          "category": meta["category"],
          "summary": meta["summary"],
          "key_takeaways": " ; ".join(meta["key_takeaways"]),
          "links": ", ".join(meta["links"]),
          "yt_script_url": "",
          "linkedin_post": outs["linkedin"],
          "facebook_post": outs["facebook"],
          "threads_post": outs["threads_x"],
          "x_post": outs["threads_x"],
          "tiktok_script": outs["tiktok"],
          "niche": NICHE,
          "status": "draft",
          "notes": "",
          "gmail_id": m["id"]
        }
        append_row(row)
    print(f"Processed {len(msgs)} messages.")

if __name__ == "__main__":
    main()
