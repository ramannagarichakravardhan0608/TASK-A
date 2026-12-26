"""Hand-coded rules. All amounts are rupees; tax is rounded down to whole rupees."""
from .models import TaxInput, TaxBreakdown, Comparison, Regime

OLD_SLABS = {"general": [(250_000, 0), (500_000, .05), (1_000_000, .20), (None, .30)],
             "senior": [(300_000, 0), (500_000, .05), (1_000_000, .20), (None, .30)],
             "super": [(500_000, 0), (1_000_000, .20), (None, .30)]}
NEW_2425 = [(300_000, 0), (600_000, .05), (900_000, .10), (1_200_000, .15), (1_500_000, .20), (None, .30)]
NEW_2526 = [(400_000, 0), (800_000, .05), (1_200_000, .10), (1_600_000, .15), (2_000_000, .20), (2_400_000, .25), (None, .30)]

def _slab_tax(income: int, slabs: list[tuple[int | None, float]]) -> int:
    tax = 0; previous = 0
    for ceiling, rate in slabs:
        upper = income if ceiling is None else min(income, ceiling)
        if upper > previous: tax += int((upper - previous) * rate)
        if ceiling is None or income <= ceiling: break
        previous = ceiling
    return tax

def _surcharge(tax: int, income: int, regime: Regime) -> int:
    rate = 0 if income <= 5_000_000 else .10 if income <= 10_000_000 else .15 if income <= 20_000_000 else .25
    if regime == "old" and income > 50_000_000: rate = .37
    raw = int(tax * rate)
    # Marginal relief: surcharge cannot exceed income above the threshold over tax at threshold.
    threshold = 0
    if income > 50_000_000: threshold = 50_000_000
    elif income > 20_000_000: threshold = 20_000_000
    elif income > 10_000_000: threshold = 10_000_000
    elif income > 5_000_000: threshold = 5_000_000
    if threshold:
        base = tax - _slab_tax(income - (income - threshold), OLD_SLABS["general"] if regime == "old" else NEW_2526)
        raw = min(raw, max(0, tax - _slab_tax(threshold, OLD_SLABS["general"] if regime == "old" else NEW_2526) + income - threshold))
    return max(0, raw)

def hra_exemption(x: TaxInput, regime: Regime) -> int:
    if regime == "new" or not x.hra_received or not x.rent_paid: return 0
    basic = x.basic_salary if x.basic_salary is not None else x.salary
    rent_minus_10 = max(0, x.rent_paid - int(.10 * basic))
    percent_basic = int((.50 if x.metro else .40) * basic)
    return min(x.hra_received, rent_minus_10, percent_basic)

def calculate(x: TaxInput, regime: Regime) -> TaxBreakdown:
    if x.salary < 0 or x.age < 0: raise ValueError("salary and age must be non-negative")
    std = min(x.salary, 50_000)
    if x.financial_year == "2025-26" and regime == "new": std = min(x.salary, 75_000)
    hra = hra_exemption(x, regime)
    via = 0
    home = 0
    if regime == "old":
        via = min(x.section_80c, 150_000) + min(x.section_80ccd1b, 50_000)
        self_cap = 25_000 if x.age >= 60 else 25_000
        parent_cap = 50_000 if x.parents_senior else 25_000
        via += min(x.section_80d_self, self_cap) + min(x.section_80d_parents, parent_cap)
        home = min(x.home_loan_interest, 200_000)
    taxable = max(0, x.salary - std - hra - via - home)
    if regime == "old":
        key = "super" if x.age >= 80 else "senior" if x.age >= 60 else "general"
        slab = _slab_tax(taxable, OLD_SLABS[key])
        rebate_limit, rebate_cap = 500_000, 12_500
    else:
        slab = _slab_tax(taxable, NEW_2526 if x.financial_year == "2025-26" else NEW_2425)
        rebate_limit, rebate_cap = (1_200_000, 60_000) if x.financial_year == "2025-26" else (700_000, 25_000)
    rebate = min(slab, rebate_cap) if x.resident and taxable <= rebate_limit else 0
    post_rebate = max(0, slab - rebate)
    surcharge = _surcharge(post_rebate, taxable, regime)
    cess = int((post_rebate + surcharge) * .04)
    total = post_rebate + surcharge + cess
    return TaxBreakdown(regime, x.salary, std, hra, via, home, taxable, slab, rebate, surcharge, cess, total,
                        ["Income-tax slabs", "standard deduction", "HRA section 10(13A)", "Chapter VI-A", "Section 87A", "4% cess"])

def compare(x: TaxInput) -> Comparison:
    old, new = calculate(x, "old"), calculate(x, "new")
    if old.tax_payable < new.tax_payable: rec, reason = "old", f"Old regime saves ₹{new.tax_payable-old.tax_payable:,} because eligible exemptions/deductions outweigh the new-regime slab advantage."
    elif new.tax_payable < old.tax_payable: rec, reason = "new", f"New regime saves ₹{old.tax_payable-new.tax_payable:,} after applying its slabs and rebate."
    else: rec, reason = "new", "Both regimes produce the same tax; new is the simpler default because it needs fewer claims."
    return Comparison(old, new, rec, reason)
