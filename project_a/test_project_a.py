import unittest
from .models import TaxInput
from .rules import calculate, compare
from .parser import parse, ClarificationNeeded

class TaxTests(unittest.TestCase):
    def test_zero_and_thresholds(self):
        for n in [0, 1, 249999, 250000, 500000, 700000, 1200000, 1500000, 5000000]:
            x=TaxInput(n)
            self.assertGreaterEqual(calculate(x,"old").tax_payable,0)
            self.assertGreaterEqual(calculate(x,"new").tax_payable,0)
    def test_hra_only_old(self):
        x=TaxInput(1_200_000, hra_received=240_000, rent_paid=360_000, metro=True, basic_salary=600_000)
        self.assertEqual(calculate(x,"new").hra_exemption,0)
        self.assertGreater(calculate(x,"old").hra_exemption,0)
    def test_deductions_only_old(self):
        x=TaxInput(1_000_000,section_80c=300_000,section_80ccd1b=100_000,home_loan_interest=300_000)
        self.assertEqual(calculate(x,"new").chapter_via,0)
        self.assertEqual(calculate(x,"old").chapter_via,200_000)
    def test_change(self):
        x=TaxInput(1_200_000,financial_year="2025-26")
        self.assertEqual(calculate(x,"new").standard_deduction,75_000)
    def test_parser_clarifies(self):
        with self.assertRaises(ClarificationNeeded): parse("I have some deductions")
    def test_parser_hinglishish(self):
        self.assertEqual(parse("meri salary 12 lakh hai, age 35 years, rent 2 lakh").salary,1_200_000)

if __name__ == "__main__": unittest.main()
