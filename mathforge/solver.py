"""Independent reference solver and intentionally flawed baselines."""
from fractions import Fraction as F
from math import isqrt
from .problems import Problem

def solve(problem, policy="exact"):
    if policy not in {"exact","heuristic","rounded"}: raise ValueError("unknown policy")
    p=problem.params;f=problem.family
    if f=="rational":
        a,b,c,d=(p[k] for k in "abcd");v=F(a,b)+F(c,d) if policy!="heuristic" else F(a+c,b+d)
    elif f=="linear":
        v=F(p["c"]-p["b"],p["a"]) if policy!="heuristic" else F(p["c"],p["a"])
    elif f=="quadratic":
        b,c=p["b"],p["c"];disc=b*b-4*c;s=isqrt(disc)
        roots=sorted({F(-b+s,2),F(-b-s,2)})
        return [str(z) for z in (roots[:1] if policy=="heuristic" else roots)]
    elif f=="probability":
        a,b=p["red"],p["blue"];v=F(a,a+b)*F(a-1,a+b-1) if policy!="heuristic" else F(a,a+b)**2
    elif f=="combinatorics":
        n,k=p["n"],p["k"];v=1
        for i in range(k): v=v*(n-i)//(i+1) if policy!="heuristic" else v*(n-i)
    elif f=="determinant":
        (a,b),(c,d)=p["matrix"];v=a*d-b*c if policy!="heuristic" else a*d+b*c
    elif f=="modular":
        a,b,m=p["base"],p["exp"],p["mod"];v=1
        if policy=="heuristic": v=(a*b)%m
        else:
            while b:
                if b&1:v=v*a%m
                a=a*a%m;b//=2
    elif f=="derivative":
        return [str(c*(1 if policy=="heuristic" else i)) for i,c in enumerate(p["coeff"]) if i]
    elif f=="system":
        (a,b),(c,d)=p["matrix"];e,g=p["rhs"]
        if policy=="heuristic":return [str(F(e,a)),str(F(g,d))]
        # Elimination, not construction parameters.
        y=F(a*g-c*e,a*d-b*c);x=F(e-b*y,a);return [str(x),str(y)]
    elif f=="series":
        v=sum(p["first"]+i*p["step"] for i in range(p["n"] if policy!="heuristic" else p["n"]-1))
    elif f=="gcd":
        a,b=p["a"],p["b"]
        if policy=="heuristic":v=min(a,b)
        else:
            while b:a,b=b,a%b
            v=a
    elif f=="integral":
        lo,hi=p["lo"],p["hi"];v=sum(F(c,i+(2 if policy=="heuristic" else 1))*(hi**(i+1)-lo**(i+1)) for i,c in enumerate(p["coeff"]))
    else:raise ValueError("unknown problem")
    if policy=="rounded" and isinstance(v,F) and v.denominator!=1:
        return str(F(str(round(float(v),2))))
    return str(v)
