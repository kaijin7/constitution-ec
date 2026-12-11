"""2009 documentary trigger, F12 milestones, and coefficient comparison.

The model never selects an applicable version for an individual proceeding.
"""
from __future__ import annotations
import argparse
from datetime import date,timedelta
import json
from pathlib import Path
from scripts.history_ledger import load,sources

OUT=Path("results/electoral-transition-2009.json")
FACTS=Path("research/electoral-transition-2009.json")

def trigger(publication:date,event:date|None)->date|None:
    return event if event is not None and event>=publication else None

def linear(cents:int,electors:int)->int:
    if any(type(x) is not int or x<0 for x in (cents,electors)):
        raise ValueError("Nonnegative integer units required")
    return cents*electors

def council(cents:int,pct:int,electors:int,floor:int|None=None)->int:
    if type(pct) is not int or not 0<=pct<=100:
        raise ValueError("Invalid percentage")
    raw=linear(cents,electors)
    if floor is not None:
        if type(floor) is not int or floor<0:raise ValueError("Invalid floor")
        raw=max(raw,floor)
    return pct*raw

def generate():
    f=load(FACTS); src=sources()
    def evidence(source,pages,role):
        m=src[source]
        if not pages or not all(type(p) is int and 1<=p<=m.get("paginas",m.get("pages")) for p in pages):
            raise ValueError("Bad source locator")
        return dict(source=source,pages=pages,sha256=m["sha256"],role=role)
    c,p=f["code"],f["proclamation"]
    publication,proclamation=(date.fromisoformat(x) for x in (c["publication"],p["date"]))
    start=trigger(publication,proclamation)
    if start is None or str(start)!=c["general_commencement_corroborated"]:
        raise ValueError("Date disagreement")
    j=p["judicial"]
    evidence_rows=[
        evidence(c["source"],c["pages"],"original_final_and_repeal_clauses"),
        evidence(j["source"],j["majority_pages"],"majority_reasoning_general_start"),
        evidence(j["source"],j["dissent_pages"],"separate_dissent_reasoning_general_start")]
    dest=[]
    for d in f["destinations"]:
        dest.append(dict(d,evidence=evidence(d["source"],d["pages"],"reviewed_destination_textual_copy")))
    m=f["mandate"]
    anchor=date.fromisoformat(m["anchor"])
    due=anchor+timedelta(days=m["days"])
    milestones=m["milestones"]
    chronological=[
        ("first_debate",milestones["first_debate"]),
        *[("second_debate",x) for x in milestones["second_debate_dates"]],
        *[("objection_consideration",x) for x in milestones["objection_consideration"]],
        ("signed",milestones["signed"]),("publication",milestones["publication"]),
        ("general_commencement",milestones["general_commencement"])]
    days=[date.fromisoformat(d) for _,d in chronological]
    if days!=sorted(days) or str(start)!=milestones["general_commencement"]:
        raise ValueError("Unexpected sequence")
    mandate=dict(hypothetical_deadline=str(due),required_action=m["required_action"],
        approval_date_reviewed=m["approval_date_reviewed"],
        chronology=[dict(stage=k,date=d,days_from_anchor=(date.fromisoformat(d)-anchor).days,
            days_from_hypothetical_deadline=(date.fromisoformat(d)-due).days) for k,d in chronological],
        instrument_found=True,material_status="instrument_found",
        legal_timing="unknown",legal_coverage_complete=False,
        evidence=[evidence(m["source"],m["pages"],"constitutional_mandate"),
          evidence(m["evidence"]["source"],m["evidence"]["pages"],"legislative_certificate")])
    comp=f["comparison"]
    pairs=[]
    for row in comp["pairs"]:
        old,new=row["old_cents"],row["transition_cents"]
        linear(old,1);linear(new,1)
        pairs.append(dict(row,delta_cents=new-old,direction="reduced" if new<old else
                          "increased" if new>old else "unchanged"))
    q=comp["council"]
    old,new=council(q["old_mayor_cents"],q["old_percent"],1),council(q["transition_mayor_cents"],q["transition_percent"],1)
    return dict(cutoff=f["cutoff"],coverage_complete=False,certified_legal_error=False,
        commencement=dict(publication=str(publication),official_proclamation=str(proclamation),
            general_start_corroborated=str(start),publication_to_start_days=(start-publication).days,
            completion_reviewed=None,retained_scope_end=None,exact_version_reviewed=False,
            individual_legal_boundary=None,evidence=evidence_rows,
            official_retrospective=p["official_retrospective"],additional_case=p["additional_case"],
            original_proclamation_recovered=p["original_resolution_recovered"]),
        destinations=dest,mandate=mandate,
        comparison=dict(pairs=pairs,council_scaled_old=old,council_scaled_transition=new,
            coefficient_equal=old==new,units="hundredth_cent_per_elector",
            synthetic_floor=dict(electors=1000,floor_cents=1000000,
                old_scaled=council(30,30,1000,1000000),transition_scaled=council(15,60,1000,1000000)),
            unmodeled=comp["unmodeled"],legal_applicability=comp["legal_applicability"],
            evidence=[evidence(comp["origin"]["source"],comp["origin"]["pages"],"express_transition_override"),
                evidence(comp["destination"]["source"],comp["destination"]["pages"],"textual_destination_copy")]))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--check",action="store_true");a=p.parse_args()
    r=generate()
    if a.check:
        if load(OUT)!=r:raise SystemExit("Snapshot mismatch")
    else:OUT.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("General start:",r["commencement"]["general_start_corroborated"],"elapsed:",r["commencement"]["publication_to_start_days"])
    print("Mandate:",r["mandate"]["hypothetical_deadline"],r["mandate"]["legal_timing"])
    print("Council coefficients:",r["comparison"]["council_scaled_old"],r["comparison"]["council_scaled_transition"])
