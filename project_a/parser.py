import re
from .models import TaxInput

class ClarificationNeeded(ValueError): pass

def _money(text, pattern):
    m=re.search(pattern, text, re.I)
    if not m: return None
    value=float(m.group(1).replace(",", "")); unit=(m.group(2) or "").lower()
    return int(value * (100000 if unit in ("lakh","lakhs","lac","l") else 10000000 if unit in ("crore","crores","cr") else 1))

def parse(text: str) -> TaxInput:
    salary=_money(text, r"(?:salary|ctc|income)[^₹\d]*(\d[\d,]*(?:\.\d+)?)\s*(lakh|lakhs|lac|crore|crores|cr|l)?")
    if salary is None: raise ClarificationNeeded("What is your annual salary/income?")
    age_m=re.search(r"\b(\d{2})\s*(?:years? old|yo|yrs?)\b|age\s*(?:is|:)?\s*(\d{2})", text, re.I)
    age=int(next(g for g in age_m.groups() if g)) if age_m else 35
    year="2025-26" if re.search(r"2025[-–]26|AY\s*2026[-–]27", text, re.I) else "2024-25"
    def v(name, aliases):
        for alias in aliases:
            z=_money(text, rf"{alias}[^₹\d]*(\d[\d,]*(?:\.\d+)?)\s*(lakh|lakhs|lac|crore|crores|cr|l)?")
            if z is not None:return z
        return 0
    parents_senior=bool(re.search(r"parents?[^.]{0,40}(?:senior|60\+|above 60|elderly)", text, re.I))
    return TaxInput(salary=salary, age=age, resident=not bool(re.search(r"non[- ]resident|nri",text,re.I)),
        hra_received=v("hra",["hra","house rent allowance"]), rent_paid=v("rent",["rent"]),
        metro=bool(re.search(r"mumbai|delhi|chennai|kolkata|metro",text,re.I)), section_80c=v("80c",[r"80c", "ppf", "elss"]),
        section_80ccd1b=v("80ccd1b",[r"80ccd\s*\(?1b\)?", "nps"]), section_80d_self=v("80dself",[r"80d", "health insurance"]),
        section_80d_parents=v("80dparents",["parents.*insurance", "parent.*medical"]), parents_senior=parents_senior,
        home_loan_interest=v("home",["home loan interest", "housing loan interest"]) , financial_year=year)
