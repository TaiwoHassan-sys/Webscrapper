import os, json
from services.openai_client import chat
from dotenv import load_dotenv
load_dotenv()

MODEL_SUMMARY = os.getenv("MODEL_SUMMARY","gpt-4o-mini")

def qa_check(platform_texts: dict):
    system = open("prompts/qa.md","r",encoding="utf-8").read()
    user = json.dumps(platform_texts, ensure_ascii=False)
    result = chat(MODEL_SUMMARY, system, user)
    try:
        return json.loads(result)
    except:
        return {"ok": False, "issues": ["qa-json-parse-failed"], "fixed": {}}
