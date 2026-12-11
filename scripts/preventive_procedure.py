"""F17 integrated scenario pilot. Numeric branches never select applicable law."""
from __future__ import annotations
import argparse
from datetime import date
import json
from pathlib import Path
from typing import Literal
from scripts import vote_identity, preventive
from scripts.history_ledger import load, sources

Gate = Literal["unknown","passed","failed"]
Rule = Literal["two_thirds","strict_majority","rounded_half_plus_one"]
OUT = Path("results/preventive-procedure-pilot.json")

def threshold(rule: Rule,n: int) -> int:
    if type(n) is not int or n<=0:
        raise ValueError("Positive membership required")
    if rule=="two_thirds": return (2*n+2)//3
    if rule=="strict_majority": return n//2+1
    if rule=="rounded_half_plus_one": return (n+3)//2
    raise ValueError("Unknown rule")

def tally_gate(reviewed: bool,rule: Rule,n: int | None,tally: dict) -> Gate:
    fields=("yes","no","blank","abstention","registered")
    if type(reviewed) is not bool or rule not in ("two_thirds","strict_majority","rounded_half_plus_one"):
        raise ValueError("Bad rule or review flag")
    if set(tally)!=set(fields) or any(type(tally[k]) is not int or tally[k]<0 for k in fields):
        raise ValueError("Bad tally")
    if n is not None and (type(n) is not int or n<0):
        raise ValueError("Bad membership")
    if not reviewed or n is None or n==0 or tally["registered"]>n or sum(tally[k] for k in fields[:-1])!=tally["registered"]:
        return "unknown"
    return "passed" if tally["yes"]>=threshold(rule,n) else "failed"

def sensitivity(complete: bool, results: list[Gate]) -> str:
    if type(complete) is not bool or any(x not in ("passed","failed","unknown") for x in results):
        raise ValueError("Bad scenario set")
    if not complete or not results or "unknown" in results: return "unresolved"
    if all(x=="passed" for x in results): return "all_pass"
    if all(x=="failed" for x in results): return "all_fail"
    return "mixed"

def integrated(qualification:Gate,timing:Gate,identity:Gate,vote:Gate)->Gate:
    xs=(qualification,timing,identity,vote)
    if any(x not in ("passed","failed","unknown") for x in xs): raise ValueError("Bad gate")
    return "failed" if "failed" in xs else "unknown" if "unknown" in xs else "passed"

def generate():
    cases={r["id"]:r["facts"] for r in load("results/case-register.json")}
    reform=cases["EC-CRE-REFORM-OBS-0001"]
    gap=cases["EC-CRE-QUANT-CAND-0001"]
    timing=cases["EC-CRE-SUSPENSION-OBS-0001"]
    obs=cases["EC-CRE-TIME-OBS-0001"]
    a={k:reform[k] for k in ("yes","no","blank","abstention","registered")}
    b=dict(yes=gap["recorded_yes"],no=29,blank=0,abstention=16,registered=121)
    def branches(tally,rules):
        return [dict(members=n,rule=r,minimum=threshold(r,n),result=tally_gate(True,r,n,tally))
                for n in (137,138) for r in rules]
    am=branches(a,("two_thirds",))
    rat=branches(b,("two_thirds","strict_majority","rounded_half_plus_one"))
    first,stop,resume,second=(date.fromisoformat(timing[k]) for k in ("first","stop","resume","second"))
    if not first<=stop<=resume<=second: raise ValueError("Unordered observed dates")
    gross=(second-first).days
    pause=(resume-stop).days
    active=gross-pause
    if (gross,pause,active)!=(timing["elapsed"],timing["pause"],timing["active"]):
        raise ValueError("Inconsistent suspension observations")
    anniversary=date(first.year+1,first.month,first.day)
    lower=(anniversary-first).days+1
    upper=lower+29
    times=[dict(suspension_applies=s,elapsed=elapsed,result="passed" if lower<=elapsed<=upper else "failed")
           for s,elapsed in ((False,gross),(True,active))]
    # Acta 930: one amendment motion and a rejected reconsideration.
    # Acta 931: ordinary statutory bill; do not run constitutional grouping.
    identity=vote_identity.audit(True,True,True,[1],[[1]])
    src=sources()
    locs=[]
    for id,pages in (("acta930",[38,40,43,44,88,89,90,91]),("acta931",[58,59,60]),("ro584",[2]),("ro568",[4,5]),("dictamen4-20",[2,5]),("presidencia",[152,153]),("lofl2025",[4,49])):
        m=src[id]
        if not all(1<=p<=m.get("paginas",m.get("pages")) for p in pages):raise ValueError("Bad source locator")
        locs.append(dict(id=id,pages=pages,sha256=m["sha256"]))
    scenarios=[dict(members=n,**preventive.audit(dict(comparison_confirmed=True,
         old_threshold=threshold("two_thirds",n),new_threshold=threshold("rounded_half_plus_one",n),available=n)))
         for n in (137,138)]
    return dict(cutoff="2026-12-10",legal_status="UNRESOLVED",certified_legal_error=False,
        sources=locs,amendment=dict(case="EC-CRE-REFORM-OBS-0001",tally=a,
        final_motion_groups=[[1]],local_identity_map={"1":"EC.CRE.2008.ART.138"},
        reconsideration=dict(yes=31,no=94,blank=0,abstention=1,registered=126,approved=False),
        grouping_conditional=identity,grouping_legal_gate="unknown",qualification="unknown",
        membership_reviewed=None,branches=am,listed_branch_sensitivity=sensitivity(True,[x["result"] for x in am]),
        universe_complete=False,robust_legal_sensitivity=sensitivity(False,[x["result"] for x in am]),actual_vote_gate=tally_gate(False,"two_thirds",None,a),
        timing=dict(window=[lower,upper],scenarios=times,listed_branch_sensitivity=sensitivity(True,[x["result"] for x in times]),legal_gate="unknown"),
        combined_legal_gate=integrated("unknown","unknown","unknown","unknown")),
        ratification=dict(case="EC-CRE-QUANT-CAND-0001",tally=b,
          scope="ordinary_statutory_bill_not_constitutional_amendment",
          allanamiento=dict(articles=[3,4,6,7,11,12],yes=114,no=0,blank=0,abstention=0,registered=114),
          ratified_targets=["ART.2","ART.5","REFORMATORY.2"],
          reconsideration=dict(yes=4,no=103,blank=0,abstention=11,registered=118,approved=False),
          constitutional_grouping="not_evaluated_out_of_scope",
          membership_reviewed=None,branches=rat,listed_branch_sensitivity=sensitivity(True,[x["result"] for x in rat]),
          universe_complete=False,robust_legal_sensitivity=sensitivity(False,[x["result"] for x in rat]),actual_vote_gate=tally_gate(False,"two_thirds",None,b),threshold_changes=scenarios,
          dates=dict(received=obs["received"],amendment="2024-05-30",voted=obs["voted"],
            calendar_elapsed=(date.fromisoformat(obs["voted"])-date.fromisoformat(obs["received"])).days,
            applicability="unknown"),combined_legal_gate="unknown"))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    result=generate()
    if args.check:
        if load(OUT)!=result:raise SystemExit("Snapshot mismatch")
    else:
        OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    for k in ("amendment","ratification"):
        print(k,result[k]["listed_branch_sensitivity"],"legal",result[k]["combined_legal_gate"])
