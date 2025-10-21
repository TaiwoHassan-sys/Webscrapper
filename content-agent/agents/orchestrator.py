import os, json
from services.openai_client import chat
from agents.writers import write_content
from agents.qa import qa_check

MODEL_SUMMARY = os.getenv("MODEL_SUMMARY","gpt-4o-mini")

def classify_and_summarize(subject, sender, date, text, links):
    system = open("prompts/classify_summarize.md","r",encoding="utf-8").read()
    user = (f"SUBJECT: {subject}\nFROM: {sender}\nDATE: {date}\n"
            f"KNOWN_LINKS: {', '.join(links) if links else 'none'}\n\n"
            f"BODY:\n{text[:5000]}")
    out = chat(MODEL_SUMMARY, system, user)
    out = out.strip().removeprefix("```json").removesuffix("```").strip()
    try:
        data = json.loads(out)
    except:
        data = {"category":"other interesting topics","summary":out[:400],
                "key_takeaways":[],"links":links or []}
    allowed = {
        "artificial intelligence & tech",
        "business management tips and models",
        "research tips",
        "data analytics tips",
        "creators, creatives & creativity",
        "other interesting topics"
    }
    if data.get("category") not in allowed:
        data["category"] = "other interesting topics"
    return data

def build_platform_outputs(summary_data):
    s = summary_data["summary"]
    t = summary_data["key_takeaways"]
    l = summary_data["links"]

    outputs = {
      "youtube":   write_content("youtube", s, t, l),
      "linkedin":  write_content("linkedin", s, t, l),
      "facebook":  write_content("facebook", s, t, l),
      "threads_x": write_content("threads_x", s, t, l),
      "tiktok":    write_content("tiktok", s, t, l),
    }
    qa = qa_check(outputs)
    if not qa.get("ok"):
        outputs.update({k:v for k,v in qa.get("fixed", {}).items() if v})
    return outputs
