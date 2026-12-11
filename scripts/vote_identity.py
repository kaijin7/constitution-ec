"""Identity-aware final voting trace, bounded to one reviewed proposal."""
from typing import Literal

Gate=Literal["unknown","passed","failed"]

def audit(applicable:bool,reliable:bool,complete:bool,
          expected:list[int],groups:list[list[int]])->Gate:
    if not all(type(x) is bool for x in (applicable,reliable,complete)):
        raise ValueError("Boolean review flags required")
    if not isinstance(expected,list) or not isinstance(groups,list) or any(
            not isinstance(g,list) for g in groups):
        raise ValueError("Expected lists of local article IDs")
    def valid(xs):
        return bool(xs) and all(type(n) is int and n>0 for n in xs) and len(xs)==len(set(xs))
    if not applicable or not reliable or not valid(expected) or not all(valid(g) for g in groups):
        return "unknown"
    flat=[n for g in groups for n in g]
    if len(flat)!=len(set(flat)) or not set(flat)<=set(expected):
        return "unknown"
    if any(len(g)>1 for g in groups):
        return "failed"
    if complete and set(flat)==set(expected):
        return "passed"
    return "unknown"
