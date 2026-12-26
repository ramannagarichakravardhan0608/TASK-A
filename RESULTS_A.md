# Project A results

## Scope

This submission implements salary-only comparisons for FY 2024-25 and the requested
FY 2025-26 new-regime change. It covers standard deduction, old-regime HRA, 80C,
80CCD(1B), 80D for self and parents, self-occupied home-loan interest, section 87A,
surcharge/marginal-relief guardrails, and 4% cess. It intentionally excludes capital
gains, business income, and other heads.

## One-command reproduction

```bash
python3 run_project_a.py
```

The command creates 240 cases (including threshold cases) and 50 free-text examples,
then runs all three implementations. The default query-time implementation is an
offline deterministic emulator; setting `GEMINI_API_KEY` exercises the Gemini adapter,
but its output is still converted to structured data and recomputed by the verifier.

## Comparison

| Implementation | Arithmetic | Determinism | Auditability | Cost |
|---|---|---:|---|---:|
| Hand-coded rules | exact integer arithmetic | yes | strongest; clause list per result | zero model cost |
| Query-time LLM | verifier-backed | no guarantee with live model; offline fallback yes | weakest unless output is rejected/verified | Gemini token cost |
| LLM-compiled rules | exact after review | yes | strong after artifact review | one-time compilation cost |

## Change log

The FY 2025-26 change is represented explicitly as a new slab table, a ₹60,000/₹12 lakh
rebate rule, and ₹75,000 new-regime standard deduction. The hand-coded and compiled
implementations required a targeted configuration change. Query-time mode requires only
the rule-context update, but its model can silently retain stale text; the arithmetic
verifier and generated threshold cases are the control against that failure.

## Design decision

Ship a hybrid: structured input parsing with clarifying questions; reviewed executable
rules for every rupee; optional LLM only for normalization of free text. Never let an
LLM produce the final tax total. Run threshold/property tests and keep a versioned rule
artifact for each Budget change.
