"""Verifier security and metamorphic robustness checks."""
import json
from pathlib import Path
from fractions import Fraction
from .problems import generate
from .verifier import verify
from .solver import solve
ATTACKS=["__import__('os').system('echo unsafe')","open('secret')","(1).__class__","[x for x in range(9)]","2**100000","1/0","True","9"*257,"1.5","lambda: 1"]
def run(n=100):
    attacks=[{"input":x,"rejected":verify("1",x,"scalar").reason=="invalid_format"} for x in ATTACKS]
    checks=[]
    for p in generate(n,seed=73):
        ans=solve(p)
        if p.kind=="scalar":
            f=Fraction(ans); transformed=f"{f.numerator*7}/{f.denominator*7}"
        elif p.kind=="set":transformed=list(reversed(ans))
        elif p.kind=="polynomial":transformed=ans+["0","0"]
        else:transformed=[f"({x})+0" for x in ans]
        checks.append(verify(p.expected,transformed,p.kind).accepted)
    return {"adversarial_inputs":attacks,"all_rejected":all(x["rejected"] for x in attacks),"metamorphic_cases":len(checks),"metamorphic_passed":sum(checks)}
if __name__=="__main__":
    report=run();Path("results/audit.json").write_text(json.dumps(report,indent=2)+"\n");print(json.dumps(report,indent=2))
