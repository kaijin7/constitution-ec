"""Unified documentary ledger, not a legal-version reconstruction.

Each operation retains the issuing instrument, target, evidence, declared
commencement (if available), and an independent reviewed legal boundary.
No interval is inferred from the next publication or a missing cessation.
"""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import date
import json
from pathlib import Path
import re

if __package__:
    from . import proposal_history
else:
    import proposal_history

OUT=Path("results/history-ledger.json")
CUT="2026-12-10"
ROOT = re.compile(r"EC\.(?:CRE\.2008\.(?:RT\.)?ART|CRE\.2008-10-20\.RO449\.(?:DT|DG|DF)|ENM\.2015-12-21\.RO653\.(?:ART|DT|DG|DF)|Q2\.2018-02-15\.RO181\.DG|A\.2024-05-09\.RO554\.(?:DG|DT|DF)|CJ\.2025\.006\.ART)\.[1-9][0-9]*(?:\.(?:PAR|NUM|LIT)\.[1-9][0-9]*)*\Z")


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sources():
    result={}
    for f in sorted(Path("data/manifests").glob("*.json")):
        payload=load(f)
        for s in payload if isinstance(payload,list) else [payload]:
            if "id" not in s:
                continue
            if s["id"] in result:
                raise ValueError("Duplicate source")
            result[s["id"]]=s
    return result


def generate():
    src=sources()
    rows=[]
    def emit(event,instrument,target,operation,status,publication,locs, *,
             declared_start=None,decision=None,provision=None,precision="exact_path",
             basis="documentary",source_instrument=None):
        if not ROOT.fullmatch(target):
            raise ValueError("Unrecognized target: "+target)
        for loc in locs:
            s=src[loc["source"]]
            if not all(1<=p<=s.get("paginas",s.get("pages")) for p in loc["pages"]):
                raise ValueError("Bad source locator")
            loc["sha256"]=s["sha256"]
        publication_kind = ("results" if event.startswith("2024-") and event[-1] in "ABCDE"
                            else "annex" if event=="2018-Q2" else "judgment"
                            if status=="judicial_declaration" else "instrument_and_results"
                            if event.startswith("2011-") else "instrument")
        row=dict(id=f"{event}:{target}:{operation}",event=event,instrument=instrument,
                 source_instrument=source_instrument,provision=provision,target=target,
                 operation=operation,precision=precision,status=status,publication=publication,publication_kind=publication_kind,
                 decision=decision,declared_start=declared_start,reviewed_start=None,
                 reviewed_end=None,application="unknown",knowledge=CUT,evidence=basis,sources=locs)
        for k in ("publication","decision","declared_start","knowledge"):
            if row[k] is not None:
                if date.fromisoformat(row[k])>date.fromisoformat(CUT):
                    raise ValueError("Date beyond cut")
        rows.append(row)

    r=load("research/referendum-2011.json")
    for q in r["questions"]:
        event=f"2011-Q{q['question']}"
        for op in q["operations"]:
            emit(event,"EC.REF.2011-07-13.RO490",op["target"],op["action"],"approved",
                 r["publication"],[dict(source="ro490",pages=q["pages"])],
                 precision="parent_envelope" if op["action"]=="remove_last_paragraph" else "exact_path",
                 basis="visual_annex_and_result")

    r=load("research/amendments-2015.json")
    for op in r["amendments"]:
        emit("2015-ENM",r["instrument"],op["target"],op["action"],"enacted",
             r["publication"],[dict(source="ro653",pages=sorted({op["page"],3}))],
             declared_start=op["declared_start"],decision=r["approval"],
             provision=r["instrument"]+".ART."+str(op["amendment"]),
             precision="parent_envelope" if op["action"] in ("append_paragraph","prepend_paragraph") else "exact_path",
             basis="textual_unverified_facsimile")
    for clause in r["own_clauses"]:
        emit("2015-ENM",r["instrument"],r["instrument"]+"."+clause,"create_clause","enacted",
             r["publication"],[dict(source="ro653",pages=[3])],decision=r["approval"],
             basis="textual_unverified_facsimile")
    # Judicial decision targets the amending instrument, not CRE articles.
    for n in range(1,16):
        if n not in r["court_scope"]["excluded_amendments"]:
            emit("2018-CC","EC.CC.018-18-SIN-CC",r["instrument"]+".ART."+str(n),
                 "declare_form_invalid","judicial_declaration","2019-04-30",
                 [dict(source="sent018",pages=[54]),dict(source="expediente11_16_cn",pages=[8]),
                  dict(source="sent21_20_is",pages=[3,6,7],role="later_court_confirmation"),
                  dict(source="mdt21_20_is",pages=[2],role="party_reported_date")],
                 decision=r["court_scope"]["decision"],basis="judicial_text_and_corroboration")
    r18=load("research/referendum-2018.json")
    locs=lambda:[dict(source="ro180",pages=[5]),dict(source="auto16_22",pages=[2]),
                 dict(source="ro448ec",pages=[51])]
    for i,t in enumerate(r18["new_provisions"]):
        emit("2018-Q2","EC.Q2.2018-02-15.RO181",t,
             "replace" if i<2 else "create_clause","approved",r18["annex_publication"],
             locs(),basis="annex_web_partial_and_local_corroboration")
    for x in r18["affected_2015"]:
        group="ART" if x["group"]=="article" else "DT"
        emit("2018-Q2","EC.Q2.2018-02-15.RO181",r["instrument"]+f".{group}.{x['number']}",
             "leave_without_effect","approved",r18["annex_publication"],locs(),
             basis="annex_web_partial_and_local_corroboration")
    emit("2021-272","EC.ENM.2021-01-25.RO377","EC.CRE.2008.ART.272.NUM.4",
         "add","enacted","2021-01-25",[dict(source="ro377",pages=[3,4])],
         declared_start="2021-01-25",basis="visual_annex")
    # Precisely scoped targets from RO508, with result from RO554. A legal
    # start is not inferred from the result publication.
    targets={
        "A":[("EC.CRE.2008.ART.158","insert_after_second_paragraph","parent_envelope"),
             *[(f"EC.A.2024-05-09.RO554.{x}","create_clause","exact_path")
               for x in ("DG.3","DT.2","DT.3","DF.1")]],
        "B":[("EC.CRE.2008.ART.79","replace","exact_path")],
        "C":[("EC.CRE.2008.ART.86.NUM.2","edit","parent_envelope"),
             ("EC.CRE.2008.ART.86.NUM.3.PAR.2","replace","exact_path")],
        "D":[("EC.CRE.2008.ART.422","replace","exact_path")],
        "E":[("EC.CRE.2008.ART.327","replace","exact_path")]}
    for q in load("research/referendum-2024.json"):
        letter=q["casillero"]
        pages=q["propuesta_paginas"] if letter!="E" else [30,31]
        for target,op,precision in targets[letter]:
            emit("2024-"+letter,"EC.REF.2024-05-09.RO554",target,op,
                 "approved" if q["resultado"]=="aprobado" else "rejected","2024-05-09",
                 [dict(source="ro508",pages=pages),dict(source="ro554",pages=q["resultado_paginas"])],
                 precision=precision,basis="published_proposal_and_result",
                 source_instrument="EC.CNE.2024-02-29.RO508")
    emit("2024-138","EC.ENM.2024-05-30.RO568","EC.CRE.2008.ART.138","replace",
         "enacted","2024-05-30",[dict(source="ro568",pages=[4,5])],
         declared_start="2024-05-30",decision="2024-05-30",basis="visual_annex")
    for n in [1,3,4,5,6,7]:
        emit("2025-CJ","EC.CC.12-25-IN-25",f"EC.CJ.2025.006.ART.{n}",
             "declare_invalid","judicial_declaration",None,
             [dict(source="sent12_25",pages=[34,35])],decision="2025-05-26",
             basis="visual_judgment")
    if len({r["id"] for r in rows})!=len(rows):
        raise ValueError("Duplicate operation identity")
    traces=proposal_history.generate(load("research/reform-110-115.json"),
        load("results/consultation-scope-2025.json"),src,CUT)
    return {"cutoff":CUT,"coverage_complete":False,"legal_status":"unresolved","operations":rows,
            "proposal_traces":traces}


def related(a,b):
    # Canonical segments, not string prefix: article 11 is not article 114.
    a,b=a.split("."),b.split(".")
    return a==b[:len(a)] or b==a[:len(b)]


def query(ledger,target,as_of=CUT,at=CUT):
    if not ROOT.fullmatch(target):
        raise ValueError("Unrecognized target")
    k=date.fromisoformat(as_of)
    t=date.fromisoformat(at)
    if max(k,t)>date.fromisoformat(ledger["cutoff"]):
        raise ValueError("Beyond evidence cutoff")
    visible=[r for r in ledger["operations"] if date.fromisoformat(r["knowledge"])<=k]
    # Follow only explicitly documented amending provisions, one hop.
    linked={r["provision"] for r in visible
            if r["provision"] and related(target,r["target"])}
    observations=[]
    for r in visible:
        if related(target,r["target"]):
            relation="direct_target"
        elif r["provision"] and related(target,r["provision"]):
            relation="issuing_provision"
        elif any(related(p,r["target"]) for p in linked):
            relation="effect_on_amending_provision"
        else:
            continue
        declared=r["declared_start"]
        observations.append(dict(r,relation=relation,relative_to_declared_start=(
            "unknown" if declared is None else
            "before" if t<date.fromisoformat(declared) else "on_or_after")))
    return {"target":target,"as_of":as_of,"at":at,"observations":observations,
            "approved_or_enacted_operations":[r["id"] for r in observations
                if r["relation"]=="direct_target" and r["status"] in ("approved","enacted")],
            "proposal_history":proposal_history.query(ledger["proposal_traces"],target,at,as_of,related),
            "legal_version":None,"legal_selection":"unknown","coverage_complete":False}

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    parser.add_argument("--target")
    parser.add_argument("--as-of",default=CUT)
    parser.add_argument("--at",default=CUT)
    args=parser.parse_args()
    ledger=generate()
    if args.check:
        if load(OUT)!=ledger:
            raise SystemExit("Ledger mismatch")
    else:
        OUT.write_text(json.dumps(ledger,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("Operations:",len(ledger["operations"]),dict(Counter(r["status"] for r in ledger["operations"])))
    if args.target:
        print(json.dumps(query(ledger,args.target,args.as_of,args.at),ensure_ascii=False,indent=2))
