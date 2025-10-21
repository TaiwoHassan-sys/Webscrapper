import os
from services.openai_client import chat
from dotenv import load_dotenv
load_dotenv()

MODEL_WRITER = os.getenv("MODEL_WRITER","gpt-4o")
NICHE = os.getenv("NICHE","{NICHE_PLACEHOLDER}")

def _read(p): 
    with open(p, "r", encoding="utf-8") as f: 
        return f.read()

PROMPTS = {
  "youtube": _read("prompts/writer_youtube.md"),
  "linkedin": _read("prompts/writer_linkedin.md"),
  "facebook": _read("prompts/writer_facebook.md"),
  "threads_x": _read("prompts/writer_threads_x.md"),
  "tiktok": _read("prompts/writer_tiktok.md"),
}

def write_content(kind, summary, takeaways, links):
    user = f"""NICHE: {NICHE}
INPUT:
summary: {summary}
takeaways: {takeaways}
links: {links}"""
    system = PROMPTS[kind]
    return chat(MODEL_WRITER, system, user)
