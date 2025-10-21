import csv
from agents.orchestrator import classify_and_summarize

with open("eval/eval_cases.csv", newline='', encoding="utf-8") as f:
    reader = csv.DictReader(f)
    total=ok=0
    for r in reader:
        total+=1
        out = classify_and_summarize(r["subject"], r["sender"], r["date"], r["text"], [])
        passed = (out["category"] == r["expected_category"])
        print(r["subject"][:60], "=>", out["category"], "| expected:", r["expected_category"], "|", "PASS" if passed else "FAIL")
        ok += int(passed)
    print(f"{ok}/{total} passed")
