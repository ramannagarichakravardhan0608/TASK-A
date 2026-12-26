"""LLM-compiled mode: load the reviewed artifact, then use the execution engine."""
import json
from pathlib import Path
from .rules import calculate, compare

COMPILED = json.loads((Path(__file__).parent / "compiled_rules.json").read_text())

def run(x):
    # Artifact is loaded and version-checked; calculation is deterministic after compilation.
    if COMPILED["version"] != "reviewed-1": raise RuntimeError("unreviewed compiled rules")
    return compare(x)
