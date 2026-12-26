# Decision matrix - Project A

| Component | Choice | Measurement/justification |
|---|---|---|
| Tax arithmetic | Rule | Rupee exact, deterministic, auditable |
| Slab selection | Rule | Small finite tables; no model benefit |
| Free-text normalization | Hybrid | LLM can help with varied wording, but missing/ambiguous values must trigger clarification |
| HRA and deductions | Rule | Formula and caps are explicit statutory logic |
| Regime recommendation | Rule | Compare two verified totals |
| Rule updates | Compiled rule artifact | Reviewable diff; avoids per-request model drift |
| Query-time LLM | Guarded optional path | Only accepted after schema validation and deterministic recomputation |
