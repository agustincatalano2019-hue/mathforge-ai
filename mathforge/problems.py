"""Parameterized problems with construction-based exact ground truth."""
from dataclasses import dataclass,asdict
from fractions import Fraction as F
from math import comb
import random
@dataclass(frozen=True)
class Problem:
    id:str
    family:str
    prompt:str
    params:dict
    kind:str
    expected:object

FAMILIES=("rational","linear","quadratic","probability","combinatorics","determinant","modular","derivative","system","series","gcd","integral")
def generate(n=100,seed=42):
    if n<1: raise ValueError("positive n required")
    r=random.Random(seed)
    for family in FAMILIES:
        for i in range(n):
            a,b,c,d=[r.randint(2,30) for _ in range(4)]
            x,y=r.randint(-12,12),r.randint(-12,12)
            kind="scalar"
            if family=="rational":
                p=dict(a=a,b=b,c=c,d=d); q=f"Compute {a}/{b} + {c}/{d}."; gold=str(F(a*d+b*c,b*d))
            elif family=="linear":
                p=dict(a=a,b=b,c=a*x+b); q=f"Solve {a}x + {b} = {p['c']}.";gold=str(x)
            elif family=="quadratic":
                p=dict(b=-(x+y),c=x*y);q=f"Find the distinct roots of x^2 + ({p['b']})x + ({p['c']}) = 0.";gold=list(map(str,sorted({x,y})));kind="set"
            elif family=="probability":
                p=dict(red=a,blue=b);q=f"An urn has {a} red and {b} blue balls. Probability of two red without replacement?";gold=str(F(a*(a-1),(a+b)*(a+b-1)))
            elif family=="combinatorics":
                p=dict(n=a+b,k=a);q=f"How many subsets of size {a} from {a+b} objects?";gold=str(comb(a+b,a))
            elif family=="determinant":
                p=dict(matrix=[[a,b],[c,d]]);q=f"Compute determinant of {p['matrix']}.";gold=str(a*d-b*c)
            elif family=="modular":
                p=dict(base=a,exp=b,mod=c);q=f"Compute {a}^{b} mod {c}.";gold=str(pow(a,b,c))
            elif family=="derivative":
                p=dict(coeff=[a,b,c,d]);q=f"Differentiate polynomial with ascending coefficients {p['coeff']}; return ascending coefficients.";gold=list(map(str,[b,2*c,3*d]));kind="polynomial"
            elif family=="system":
                if a*d==b*c: d+=1
                p=dict(matrix=[[a,b],[c,d]],rhs=[a*x+b*y,c*x+d*y]);q=f"Solve Ax=b: A={p['matrix']}, b={p['rhs']}. Return [x,y].";gold=[str(x),str(y)];kind="vector"
            elif family=="series":
                p=dict(first=x,step=y,n=a);q=f"Sum {a} arithmetic terms starting at {x} with step {y}.";gold=str(a*(2*x+(a-1)*y)//2)
            elif family=="gcd":
                from math import gcd
                p=dict(a=a*c,b=b*c);q=f"Compute gcd({p['a']},{p['b']}).";gold=str(gcd(p["a"],p["b"]))
            else:
                p=dict(coeff=[a,b,c],lo=0,hi=d);q=f"Integrate {a}+{b}x+{c}x^2 from 0 to {d}.";gold=str(a*d+F(b*d*d,2)+F(c*d**3,3))
            yield Problem(f"{seed}-{family}-{i}",family,q,p,kind,gold)
