"""Literal predicate partition audit: electoral law indispensable to CRE art.253.

Observed predicates are separated from priority, gap filling and legal validity.
No unrestricted search over all Ecuadorian laws.
"""
from __future__ import annotations
import argparse,json
from pathlib import Path
from itertools import product
from scripts.history_ledger import load,sources
from scripts.apportionment_2009 import independent,POLICIES

OUT=Path("results/population-boundaries.json")
FACTS=Path("research/population-boundaries.json")
# (inclusive lower, inclusive upper or None, output)
RULES={
 "156":[(400002,None,15),(300002,None,13),(200002,None,11),(100002,None,9),(50002,None,7),(0,49999,5)],
 "152":[(0,999999,15),(1000001,None,19),(2000001,None,21),(3000001,None,25)],
 "150_152_split":[(8,12,2),(14,18,3),(19,None,4)],
 "158":[(0,50000,5),(50001,None,7)],
}

def raw(rules,n):
    if type(n) is not int or n<0:raise ValueError("Invalid population/count")
    return [v for lo,hi,v in rules if lo<=n and (hi is None or n<=hi)]

def partition(rules):
    cuts={0}
    for lo,hi,v in rules:
        if type(lo) is not int or lo<0 or (hi is not None and (type(hi) is not int or hi<lo)):
            raise ValueError("Invalid interval")
        cuts.add(lo)
        if hi is not None:cuts.add(hi+1)
    cuts=sorted(cuts)
    return [dict(start=lo,end=cuts[i+1]-1 if i+1<len(cuts) else None,
                 literal_outputs=raw(rules,lo),
                 status="unlisted" if not raw(rules,lo) else "overlap" if len(raw(rules,lo))>1 else "unique")
            for i,lo in enumerate(cuts)]

def generate():
    f=load(FACTS);src=sources()
    a=f["borbon"]
    if a["urban"]+a["rural"]!=a["population"] or sum(a["allocation"])!=a["total_seats"]:
        raise ValueError("Bad official control")
    actual=sorted({independent(a["total_seats"],a["urban"],a["rural"],b,c) for b,c in POLICIES})
    return dict(scope="limited literal model; not legal interpretation",
        source=dict(id="ro578",sha256=src["ro578"]["sha256"],pages=[25,26]),
        corroboration=f["corroboration"],partition={k:partition(v) for k,v in RULES.items()},
        borbon=dict(a,literal_total_candidates=raw(RULES["156"],a["population"]),
                    model_allocations=[list(x) for x in actual],
                    matches_all_tie_policies=actual==[tuple(a["allocation"])]),
        interpretation_reviewed=False,legal_coverage_complete=False,certified_legal_error=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--check",action="store_true");a=p.parse_args()
    r=generate()
    if a.check:
        if load(OUT)!=r:raise SystemExit("Snapshot mismatch")
    else:OUT.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("Literal gaps:",{k:[(x["start"],x["end"]) for x in v if x["status"]=="unlisted"] for k,v in r["partition"].items()})
    print("Borbón control",r["borbon"]["matches_all_tie_policies"])
