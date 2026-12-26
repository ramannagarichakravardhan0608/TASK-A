from dataclasses import dataclass, field
from typing import Literal

Regime = Literal["old", "new"]

@dataclass
class TaxInput:
    salary: int
    age: int = 35
    resident: bool = True
    hra_received: int = 0
    rent_paid: int = 0
    metro: bool = False
    section_80c: int = 0
    section_80ccd1b: int = 0
    section_80d_self: int = 0
    section_80d_parents: int = 0
    parents_senior: bool = False
    home_loan_interest: int = 0
    financial_year: str = "2024-25"
    basic_salary: int | None = None

@dataclass
class TaxBreakdown:
    regime: Regime
    gross_salary: int
    standard_deduction: int
    hra_exemption: int
    chapter_via: int
    home_loan_interest: int
    taxable_income: int
    slab_tax: int
    rebate_87a: int
    surcharge: int
    cess: int
    tax_payable: int
    citations: list[str] = field(default_factory=list)

@dataclass
class Comparison:
    old: TaxBreakdown
    new: TaxBreakdown
    recommended: Regime
    reason: str
