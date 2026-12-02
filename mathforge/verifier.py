"""Bounded exact arithmetic parser. Never evaluates arbitrary Python code."""
import ast
from fractions import Fraction
from dataclasses import dataclass

MAX_BITS=512
MAX_CHARS=256
def bounded(x):
    if max(x.numerator.bit_length(),x.denominator.bit_length())>MAX_BITS:
        raise ValueError("numeric bound exceeded")
    return x
def scalar(text):
    if not isinstance(text,str) or len(text)>MAX_CHARS:
        raise ValueError("invalid expression length")
    tree=ast.parse(text.strip(),mode="eval")
    if sum(1 for _ in ast.walk(tree))>80: raise ValueError("expression too complex")
    def walk(n):
        if isinstance(n,ast.Constant) and type(n.value) is int:
            return bounded(Fraction(n.value))
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.USub,ast.UAdd)):
            v=walk(n.operand); return -v if isinstance(n.op,ast.USub) else v
        if isinstance(n,ast.BinOp):
            a,b=walk(n.left),walk(n.right)
            if isinstance(n.op,ast.Add): return bounded(a+b)
            if isinstance(n.op,ast.Sub): return bounded(a-b)
            if isinstance(n.op,ast.Mult): return bounded(a*b)
            if isinstance(n.op,ast.Div): return bounded(a/b)
            if isinstance(n.op,ast.Pow):
                if b.denominator!=1 or abs(b)>16: raise ValueError("exponent bound")
                return bounded(a**int(b))
        raise ValueError("unsupported syntax")
    return walk(tree.body)
def canonical(raw,kind):
    if kind=="scalar": return scalar(raw)
    if kind not in {"vector","set","polynomial"}: raise ValueError("invalid kind")
    if not isinstance(raw,list) or len(raw)>32 or not raw: raise ValueError("invalid sequence")
    values=tuple(scalar(x) for x in raw)
    if kind=="set": return frozenset(values)
    if kind=="polynomial":
        while len(values)>1 and values[-1]==0: values=values[:-1]
    return values

@dataclass(frozen=True)
class Verdict:
    accepted: bool
    reason: str

def verify(expected,candidate,kind):
    try: gold=canonical(expected,kind)
    except (ValueError,SyntaxError,ZeroDivisionError,OverflowError,TypeError): raise ValueError("invalid ground truth")
    try: actual=canonical(candidate,kind)
    except (ValueError,SyntaxError,ZeroDivisionError,OverflowError,TypeError,RecursionError): return Verdict(False,"invalid_format")
    return Verdict(actual==gold,"exact_match" if actual==gold else "mathematical_mismatch")
