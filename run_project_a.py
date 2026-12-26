import json, time, statistics, subprocess, sys
from project_a.models import TaxInput
from project_a.rules import compare
from project_a.compiled import run as compiled_run
from project_a.query_time_llm import run as llm_run

def main():
    subprocess.run([sys.executable,"-m","project_a.generate_tests"],check=True)
    cases=json.load(open("project_a/generated_cases.json"))
    for name, fn in [("hand-coded",compare),("query-time-llm",llm_run),("llm-compiled",compiled_run)]:
        timings=[]; outputs=[]
        for row in cases:
            x=TaxInput(**row["input"]); t=time.perf_counter(); result=fn(x); timings.append(time.perf_counter()-t); outputs.append((result.old.tax_payable,result.new.tax_payable))
        deterministic=all(fn(TaxInput(**cases[0]["input"])).old.tax_payable==outputs[0][0] for _ in range(10))
        accuracy=sum(a==b for a,b in zip(outputs,[ (r["old_tax"],r["new_tax"]) for r in cases]))/len(cases)
        print(f"{name}: exact_accuracy={accuracy:.3f} median_ms={statistics.median(timings)*1000:.3f} deterministic_10x={deterministic} cost_per_1000=0 (offline)")
    print(f"generated {len(cases)} tax cases and {len(json.load(open('project_a/plain_language_cases.json')))} descriptions")

if __name__ == "__main__": main()
