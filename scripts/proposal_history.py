"""Documentary lifecycle of the identified 2025 partial-reform proposal.

Stages are observations, not a comprehensive legal procedure. Only one
proposal is normalized. A terminal exclusion/rejection is proposal-specific.
"""
from __future__ import annotations
from datetime import date
from typing import Literal

Stage = Literal["initial","requested","route_qualified","assembly_approved",
                "authorized","excluded","called","held","accepted","rejected"]

NEXT: dict[Stage, tuple[Stage,...]] = {
    "initial":("requested",), "requested":("route_qualified",),
    "route_qualified":("assembly_approved",),
    "assembly_approved":("authorized","excluded"), "authorized":("called",),
    "excluded":(), "called":("held",), "held":("accepted","rejected"),
    "accepted":(), "rejected":(),
}

def replay(stages: list[Stage]) -> Stage | None:
    state: Stage = "initial"
    for step in stages:
        if step not in NEXT[state]:
            return None
        state=step
    return state

def eligibility(stage: Stage, scope_eligible: bool) -> bool:
    return stage=="accepted" and scope_eligible is True

def generate(f:dict, scope:dict, sources:dict, cutoff:str) -> list[dict]:
    a,c,b,r,i=(f[k] for k in ("assembly","control","ballot","result","initiative"))
    if scope["case"]!=f["case"] or scope["original_targets"]!=a["targets"] or scope["authorized_targets"]!=c["allowed"] or scope["ballot_targets"]!=b["targets"] or scope["excluded_targets"]!=c["excluded"]:
        raise ValueError("Proposal evidence mismatch")
    for ids in (a["targets"],c["allowed"],c["excluded"],b["targets"]):
        if any(type(n) is not int or n<=0 for n in ids) or len(ids)!=len(set(ids)):
            raise ValueError("Invalid target identifiers")
    votes=[r["yes"],r["no"]]
    if any(type(n) is not int or n<0 for n in votes):
        raise ValueError("Invalid result counts")
    observed="accepted" if votes[0]>votes[1] else "rejected" if votes[0]<votes[1] else "unresolved"
    if scope["outcome"]!=observed:
        raise ValueError("Result mismatch")
    elig={row["target"]:row["eligible"] for row in scope["eligibility"]}
    if set(elig)!=set(a["targets"]) or any(type(v) is not bool for v in elig.values()):
        raise ValueError("Eligibility projection mismatch")
    if scope["outcome"] not in ("accepted","rejected") or scope["actual_scope"]!="passed":
        raise ValueError("This projection requires a resolved outcome and reviewed scope")
    if set(a["targets"]) != set(c["allowed"]) | set(c["excluded"]) or set(c["allowed"]) & set(c["excluded"]) or set(b["targets"])!=set(c["allowed"]):
        raise ValueError("Incomplete projection for this case")
    def local(source,pages,role):
        m=sources[source]
        if not pages or not all(1<=p<=m.get("paginas",m.get("pages")) for p in pages):
            raise ValueError("Invalid locator")
        return dict(source=source,pages=pages,sha256=m["sha256"],role=role)
    def external(row,role):
        if row["local_sha256"] is not None or row["visual_web_review"] is not True:
            raise ValueError("External evidence must retain its actual grade")
        return dict(url=row["url"],pages=row["pages"],sha256=None,
                    role=role,evidence="prior_web_visual_review")
    result=[]
    for n in a["targets"]:
        target=f"EC.CRE.2008.ART.{n}"
        def event(stage,when,evidence):
            return dict(id=f"{f['case']}:{target}:{stage}",proposal=f["case"],
                        target=target,stage=stage,date=when,knowledge=cutoff,
                        evidence=evidence)
        events=[
            event("requested",i["date"],[local("dictamen6_24_rc24",[1,2,3],"court_account_of_request")]),
            event("route_qualified",i["route_date"],[local("dictamen6_24_rc24",[14],"operative_route_decision")]),
            event("assembly_approved",a["date"],[local(a["source"],[6,7],"approved_project_text")])]
        if n in c["excluded"]:
            events.append(event("excluded",c["date"],[local(c["source"],[13,14,16],"scope_exclusion")]))
        else:
            events.extend([
                event("authorized",c["date"],[local(c["source"],[14,15,16],"conditional_scope_authorization")]),
                event("called",b["call_date"],[external(b,"call")]),
                event("held",r["vote_date"],[external(r,"reported_poll_date")]),
                event(scope["outcome"],r["proclaimed"],[external(r,"proclaimed_result")])])
        dates=[date.fromisoformat(x["date"]) for x in events]
        if dates!=sorted(dates) or any(d>date.fromisoformat(cutoff) for d in dates):
            raise ValueError("Nonchronological proposal trace")
        stage=replay([x["stage"] for x in events])
        if stage is None:
            raise ValueError("Invalid proposal trace")
        result.append(dict(proposal=f["case"],target=target,events=events,
                           final_observed_stage=stage,
                           eligible_for_incorporation=eligibility(stage,elig[n]),
                           legal_version=None,coverage_complete=False))
    return result

def query(traces:list[dict],target:str,at:str,as_of:str,related)->list[dict]:
    t,k=date.fromisoformat(at),date.fromisoformat(as_of)
    out=[]
    for tr in traces:
        if not related(tr["target"],target):continue
        visible=[e for e in tr["events"] if date.fromisoformat(e["knowledge"])<=k]
        if not visible:
            continue
        events=[e for e in visible if date.fromisoformat(e["date"])<=t]
        stage=replay([e["stage"] for e in events])
        out.append(dict(proposal=tr["proposal"],target=tr["target"],
                        events=events,observed_stage=stage,
                        incorporation_status=("blocked_by_observed_outcome" if stage in ("excluded","rejected")
                                              else "not_established"),
                        legal_version=None,coverage_complete=False))
    return out
