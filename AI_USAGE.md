# AI usage note

I used an AI coding workflow to inspect the assignment, search the named official
Income Tax Department sources, and draft the implementation structure. The important
review step was rejecting the model's initial tendency to treat the new regime as
eligible for old-regime Chapter VI-A deductions. The final code makes regime eligibility
explicit and has tests asserting that HRA, 80C, 80CCD(1B), 80D and home-loan interest
are zeroed in the new regime.

External sources consulted:

- Income Tax Department, New vs Old Tax Regime FAQs: https://www.incometax.gov.in/iec/foportal/help/new-tax-vs-old-tax-regime-faqs
- Income Tax Department, Salaried Individuals for AY 2026-27: https://www.incometax.gov.in/iec/foportal/help/individual/return-applicable-1
- Income Tax Department, Income Tax Calculator: https://www.incometax.gov.in/iec/foportal/help/all-topics/e-filing-services/income-tax-calculator
