# Content Manager AI Agent (Code)

## What it does
Gmail (label: `Newsletters`) ➜ Classify & Summarize ➜ Write drafts for YouTube, LinkedIn, Facebook, Threads, X, TikTok ➜ Append to Google Sheet (**Content Hub**). Optional FastAPI endpoint to trigger runs.

## Setup
1. Python 3.10+
2. Create `.env` from template (set OPENAI_API_KEY, SHEET_NAME, NICHE, etc.)
3. Google Cloud:
   - Enable **Gmail API** + **Google Sheets API**
   - Download **OAuth Client (Desktop)** as `data/credentials.json`
   - Create a **Service Account** for Sheets; download JSON as `data/service_account.json`
   - Create Sheet named `Content Hub`; share it with the service account email (Editor)
4. Install deps:
   ```bash
   pip install -r requirements.txt
```

## Run (first time triggers Gmail auth)

```bash
python run_daily.py
```

## FastAPI (optional)

```bash
uvicorn serve:app --host 0.0.0.0 --port 8000
# Then POST /run to trigger
```

### Chat Interface

Visit [http://localhost:8000](http://localhost:8000) after starting FastAPI to access a chat-inspired control room. Use it to:

* Send `run` to execute the end-to-end Gmail ➜ Sheets pipeline.
* Review stdout/stderr returned inline beneath the assistant's reply.
* Ask for setup guidance if credentials or environment variables are missing.

The interface is responsive and dark-mode friendly, so you can test the workflow on desktop or mobile without additional tooling.

## Eval

```bash
python eval/eval.py
```

## Testing

For a quick syntax check without hitting external services, compile the project:

```bash
python -m compileall .
```

## Notes

* Models: `gpt-4o-mini` for classify/summarize/QA; `gpt-4o` for YouTube script.
* Update `GMAIL_QUERY` in `.env` to tune ingestion window.
* Replace `{NICHE_PLACEHOLDER}` when you pick a niche.

