"""Generates 240 deterministic cases and 50 plain-language descriptions."""
import json, random
from pathlib import Path
from .models import TaxInput
from .rules import compare
random.seed(2026)
out=[]
thresholds=[0,1,249999,250000,299999,300000,499999,500000,599999,600000,699999,700000,899999,900000,1199999,1200000,1499999,1500000,2399999,2400000,4999999,5000000,9999999,10000000,19999999,20000000,50000000]
for i in range(240):
    salary=thresholds[i%len(thresholds)] if i<len(thresholds) else random.randint(100_000,60_000_000)
    x=TaxInput(salary,age=random.choice([25,59,60,79,80]),hra_received=random.choice([0,100_000,300_000]),rent_paid=random.choice([0,120_000,360_000]),metro=random.choice([False,True]),section_80c=random.choice([0,50_000,150_000,300_000]),section_80ccd1b=random.choice([0,50_000,100_000]),section_80d_self=random.choice([0,25_000,50_000]),section_80d_parents=random.choice([0,25_000,50_000]),parents_senior=random.choice([False,True]),home_loan_interest=random.choice([0,100_000,200_000,300_000]),financial_year=random.choice(["2024-25","2025-26"]))
    c=compare(x); out.append({"input":x.__dict__,"old_tax":c.old.tax_payable,"new_tax":c.new.tax_payable,"recommended":c.recommended})
Path(__file__).parent.joinpath("generated_cases.json").write_text(json.dumps(out,indent=2))
phrases=[]
for i in range(50): phrases.append(f"My salary is {random.choice([6,8,12,18,30])} lakh, I am {random.choice([28,35,61])} years old, and I paid {random.choice([0,1,3])} lakh rent; please compare both regimes.")
Path(__file__).parent.joinpath("plain_language_cases.json").write_text(json.dumps(phrases,indent=2))
