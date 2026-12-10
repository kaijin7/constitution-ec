"""Scoped documentary boundaries and guarded F02/F03 evaluation."""
from dataclasses import dataclass
from datetime import date
import argparse
import json
from pathlib import Path
from typing import Literal
from scripts.history_ledger import sources, load

CUT = "2026-12-10"
OUT = Path("results/boundary-pilot.json")
Grade = Literal["declared", "corroborated", "reviewed"]


@dataclass(frozen=True)
class Boundary:
    version: str
    day: date
    known: date
    grade: Grade
    is_start: bool


def audit(b: Boundary, version: str, day: date, as_of: date, exact: bool,
          coverage: tuple[date,date] | None, review: str, before: bool) -> str:
    if type(exact) is not bool or type(before) is not bool or type(b.is_start) is not bool:
        raise ValueError("Boolean flags required")
    if b.grade not in ("declared","corroborated","reviewed") or review not in (
            "unresolved","exception_applies","exceptions_excluded"):
        raise ValueError("Invalid review classification")
    if (b.is_start != before or not exact or b.version != version or b.known > as_of or b.grade != "reviewed"
            or coverage is None or not coverage[0] <= day <= coverage[1]):
        return "unknown"
    triggered = day < b.day if before else b.day <= day
    if not triggered:
        return "no_temporal_flag"
    return {"unresolved":"unknown","exception_applies":"exception_protected",
            "exceptions_excluded":"candidate"}[review]


def generate():
    src=sources()
    rows=[]
    def add(version,kind,day,grade,locators,reason):
        locs=[]
        for source,pages,role in locators:
            s=src[source]
            if not pages or not all(1<=p<=s.get("paginas",s.get("pages")) for p in pages):
                raise ValueError("Bad locator")
            locs.append(dict(source=source,pages=pages,sha256=s["sha256"],role=role))
        date.fromisoformat(day)
        rows.append(dict(version=version,kind=kind,day=day,grade=grade,
                         known=CUT,reviewed_legal_boundary=None,sources=locs,reason=reason))
    r=load("research/amendments-2015.json")
    for n in range(1,16):
        version=r["instrument"]+".ART."+str(n)+"@RO653"
        add(version,"start","2017-05-24" if n in (2,4) else "2015-12-21",
            "declared",[("ro653",[2,3],"textual_commencement_clause")],
            "Cláusula declarada; facsímil y aplicación jurídica pendientes.")
        if n in (2,4):
            add(version,"end","2018-02-14","corroborated",
                [("ro180",[5],"result_publication"),
                 ("sent21_20_is",[3],"court_quote_of_clarification")],
                "Fecha reportada por la Corte; RO181 y revisión del alcance temporal pendientes.")
        else:
            add(version,"end","2018-08-02","corroborated",
                [("sent21_20_is",[3,6,7],"court_rule_effect_at_notification"),
                 ("mdt21_20_is",[2],"party_reports_notification_date")],
                "Regla confirmada por la Corte; fecha afirmada por parte institucional, falta constancia original.")
    add("EC.CRE.2008.ART.138@RO568","start","2024-05-30","declared",
        [("ro568",[4,5],"visual_commencement_clause")],
        "Inicio expreso por publicación; no determina aplicación a procedimientos iniciados antes.")
    add("EC.CRE.2008.ART.272.NUM.4@RO377","start","2021-01-25","declared",
        [("ro377",[3,4],"prior_visual_commencement_review")],
        "Cláusula de inicio revisada documentalmente; sin cobertura de historia posterior.")
    if len({(r["version"],r["kind"]) for r in rows}) != len(rows):
        raise ValueError("Duplicate boundary")
    # Actual dates from case register and documentary clause, not actual temporal errors.
    vote=next(r["facts"] for r in load("results/case-register.json") if r["id"]=="EC-CRE-TIME-OBS-0001")
    controls=[]
    b=next(r for r in rows if r["version"]=="EC.CRE.2008.ART.138@RO568")
    for label,day in (("receipt",vote["received"]),("vote",vote["voted"])):
        obj=Boundary(b["version"],date.fromisoformat(b["day"]),date.fromisoformat(CUT),b["grade"],b["kind"]=="start")
        controls.append(dict(label=label,date=day,version=b["version"],
             relative_to_declared_start="before" if day<b["day"] else "on_or_after",
             legal_result=audit(obj,b["version"],date.fromisoformat(day),date.fromisoformat(CUT),
                                False,None,"unresolved",True)))
    return dict(cutoff=CUT,coverage_complete=False,boundaries=rows,controls=controls,
                judicial_scope=dict(source="sent21_20_is",pages=[6,7],measure_actor="Asamblea Nacional",
                    measure="regular votación y aprobación de enmiendas de iniciativa legislativa",
                    mdt2019_373_ordered_measure=False,agreement_validity="unresolved"),
                certified_legal_error=False)


def query(report,version,at,as_of=CUT):
    day,k=date.fromisoformat(at),date.fromisoformat(as_of)
    if max(day,k)>date.fromisoformat(report["cutoff"]):
        raise ValueError("Beyond evidence cutoff")
    observations=[]
    for row in report["boundaries"]:
        if row["version"]!=version or date.fromisoformat(row["known"])>k:
            continue
        b=Boundary(version,date.fromisoformat(row["day"]),date.fromisoformat(row["known"]),
                   row["grade"],row["kind"]=="start")
        observations.append(dict(row,relative_to_reported_boundary=(
            "before" if day<b.day else "on_or_after"),
            legal_result=audit(b,version,day,k,True,None,"unresolved",b.is_start)))
    return dict(version=version,at=at,as_of=as_of,observations=observations,
                legal_status="unresolved",coverage_complete=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    p.add_argument("--version")
    p.add_argument("--at",default=CUT)
    p.add_argument("--as-of",default=CUT)
    a=p.parse_args()
    r=generate()
    if a.check:
        if load(OUT)!=r:
            raise SystemExit("Boundary snapshot mismatch")
    else:
        OUT.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    from collections import Counter
    print("Boundaries:",len(r["boundaries"]),Counter(x["grade"] for x in r["boundaries"]))
    print("Controls:",r["controls"])
    if a.version:
        print(json.dumps(query(r,a.version,a.at,a.as_of),ensure_ascii=False,indent=2))
