"""Scope of a specific constitutional referendum proposal, not legal validity."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from scripts.history_ledger import load,sources
from scripts.vote_identity import audit as vote_audit

OUT=Path("results/consultation-scope-2025.json")

def valid(xs:list[int])->bool:
    return bool(xs) and all(type(x) is int and x>0 for x in xs) and len(set(xs))==len(xs)

def extras(allowed:list[int],actual:list[int])->list[int]:
    return [n for n in actual if n not in allowed]

def scope_gate(reviewed:bool,allowed:list[int],actual:list[int])->str:
    if type(reviewed) is not bool:raise ValueError("Expected review flag")
    if not reviewed or not valid(allowed) or not valid(actual):return "unknown"
    return "failed" if extras(allowed,actual) else "passed"

def eligible(reviewed:bool,allowed:list[int],ballot:list[int],n:int,outcome:str,
             published:bool,exact_text:bool)->bool:
    if type(published) is not bool or type(exact_text) is not bool or type(n) is not int:
        raise ValueError("Invalid eligibility input")
    if outcome not in ("accepted","rejected","unresolved"):raise ValueError("Invalid outcome")
    return scope_gate(reviewed,allowed,ballot)=="passed" and n in ballot and outcome=="accepted" and published and exact_text

def generate():
    f=load("research/reform-110-115.json")
    a,c,b,r=(f[k] for k in ("assembly","control","ballot","result"))
    if set(a["targets"])!=set(c["allowed"])|set(c["excluded"]) or set(c["allowed"])&set(c["excluded"]):
        raise ValueError("Scope partition mismatch")
    if not valid(a["targets"]) or not valid(c["allowed"]) or not valid(c["excluded"]):
        raise ValueError("Invalid documentary identity")
    src=sources()
    loc=[]
    for row in (f["initiative"],a,c):
        m=src[row["source"]]
        if not all(1<=p<=m["paginas"] for p in row["pages"]):raise ValueError("Invalid locator")
        loc.append(dict(source=row["source"],pages=row["pages"],sha256=m["sha256"]))
    if any(type(r[k]) is not int or r[k]<0 for k in ("yes","no")):raise ValueError("Bad result")
    o="accepted" if r["yes"]>r["no"] else "rejected" if r["yes"]<r["no"] else "unresolved"
    # The original proposal is compared with the later authorized scope as a
    # retrospective benchmark. It was not a ballot held before judicial review.
    return dict(case=f["case"],sources=loc,external_sources=[b,r],
        original_targets=a["targets"],authorized_targets=c["allowed"],ballot_targets=b["targets"],
        excluded_targets=c["excluded"],retrospective_extra=extras(c["allowed"],a["targets"]),
        retrospective_scope=scope_gate(True,c["allowed"],a["targets"]),
        actual_scope=scope_gate(True,c["allowed"],b["targets"]),
        vote_grouping=vote_audit(False,False,False,a["targets"],[]),
        outcome=o,eligibility=[dict(target=n,eligible=eligible(True,c["allowed"],b["targets"],n,o,False,False))
                               for n in a["targets"]],
        # Counterfactual isolates the exclusion; not an alternative actual outcome.
        synthetic_yes_excluded=eligible(True,c["allowed"],b["targets"],115,"accepted",True,True),
        legal_status="UNRESOLVED",coverage_complete=False,certified_legal_error=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--check",action="store_true");a=p.parse_args()
    r=generate()
    if a.check:
        if load(OUT)!=r:raise SystemExit("Snapshot mismatch")
    else:OUT.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("Scope",r["actual_scope"],"outcome",r["outcome"],"eligible",r["eligibility"])
