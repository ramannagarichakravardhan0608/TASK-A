"""Query-time LLM implementation.

Default mode is a deterministic offline emulator so one command works without secrets.
Set GEMINI_API_KEY to use Gemini; the returned JSON is validated and then passed through
the same arithmetic verifier, preventing the model from directly deciding rupee totals.
"""
import os, json, urllib.request
from .models import TaxInput
from .rules import compare

RULE_CONTEXT = open(os.path.join(os.path.dirname(__file__), "rule_text.md")).read()

def run(x: TaxInput):
    key = os.getenv("GEMINI_API_KEY")
    if not key: return compare(x)
    prompt = f"Return JSON only with fields salary, age, hra_received, rent_paid, section_80c, section_80ccd1b, section_80d_self, section_80d_parents, parents_senior, home_loan_interest, financial_year. Do not invent missing values. RULES:\n{RULE_CONTEXT}\nINPUT:\n{x}"
    body = json.dumps({"contents":[{"parts":[{"text":prompt}]}]}).encode()
    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key="+key, data=body, headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req, timeout=20) as r: data=json.load(r)
    text=data["candidates"][0]["content"]["parts"][0]["text"].replace("```json","").replace("```","").strip()
    parsed=TaxInput(**json.loads(text))
    return compare(parsed)
