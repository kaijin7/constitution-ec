"""F15 pilot over reviewed structural identifiers and the 2011 publication.

Only an explicit overlap of listed operations is checked. No semantic effect,
chronological applicability or completeness of the graph is inferred.
"""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import argparse
import json
import re

ARTICLE = re.compile(r"(EC\.CRE\.2008\.(?:RT\.)?ART\.[1-9][0-9]*)(.*)\Z")
PROVISION = re.compile(r"(EC\.CRE\.2008-10-20\.RO449\.DT\.[1-9][0-9]*)(.*)\Z")
PART = re.compile(r"\.(PAR|NUM|LIT)\.([1-9][0-9]*)")
OUT = Path("results/historical-impact-2011.json")


@dataclass(frozen=True)
class Target:
    root: str
    path: tuple[tuple[str, int], ...]


def parse(uid: str) -> Target:
    m = ARTICLE.fullmatch(uid) or PROVISION.fullmatch(uid)
    if not m:
        raise ValueError("Unknown identity: "+uid)
    rest=m[2]
    path=[]
    while rest:
        part=PART.match(rest)
        if part is None:
            raise ValueError("Invalid path: "+uid)
        path.append((part[1],int(part[2])))
        rest=rest[part.end():]
    return Target(m[1],tuple(path))


def overlaps(a: Target,b: Target) -> bool:
    return a.root==b.root and (a.path==b.path[:len(a.path)] or b.path==a.path[:len(b.path)])


def matches(uid: str, ops: list[dict]) -> list[dict]:
    t=parse(uid)
    found=[]
    for op in ops:
        if overlaps(t,parse(op["target"])):
            # An unspecified last paragraph is represented by its parent envelope.
            # Likewise insertion after a paragraph may affect positions, not all text.
            found.append(dict(op,precision="parent_envelope" if op["action"]=="remove_last_paragraph"
                              else "structural_overlap"))
    return found


def audit(origin: str,target: str,ops: list[dict],reviewed: bool) -> dict:
    if not reviewed:
        return {"status":"unknown","origin_matches":None,"target_matches":None}
    o,t=matches(origin,ops),matches(target,ops)
    return {"status":{(False,False):"none_listed",(True,False):"origin_only",
                      (False,True):"target_only",(True,True):"both"}[bool(o),bool(t)],
            "origin_matches":o,"target_matches":t}


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def generate():
    hist=load("research/referendum-2011.json")
    ref=load("results/reference-pilot.json")
    operations=[dict(op,question=q["question"]) for q in hist["questions"] for op in q["operations"]]
    origin,target=ref["origin"],ref["target"]
    if (origin,target)!=("EC.CRE.2008.RT.ART.20","EC.CRE.2008.ART.179"):
        raise ValueError("Pilot identity changed")
    observations=[
        {"source":hist["source"],"sha256":hist["sha256"],"page":3,
         "evidence":"visual_published_annex","context":"normative_published_2011"},
        {"source":ref["source"],"sha256":ref["sha256"],"page":ref["page"],
         "line":ref["line"],"evidence":"reviewed_extraction","context":"consolidated"}
    ]
    notes=load("results/subdivision-reference-pilot.json")
    if any(r["context"]!="marked_note" for r in notes):
        raise ValueError("Review note classification")
    return {"event":"RO490-2011-07-13","legal_boundary":hist["legal_boundary"],
            "origin":origin,"target":target,"observations":observations,
            "origin_introduced_by_question":4,
            "target_replaced_by_question":5,
            "combined":audit(origin,target,operations,True),
            "by_question":[dict(question=q["question"],**audit(origin,target,
                [dict(op,question=q["question"]) for op in q["operations"]],True))
                for q in hist["questions"]],
            "excluded_editorial_observations":len(notes),
            "coverage_complete":False,"legal_status":"unresolved"}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true")
    args=p.parse_args()
    r=generate()
    if args.check:
        if r!=load(OUT):
            raise SystemExit("Snapshot mismatch")
    else:
        OUT.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("Combined event:",r["combined"]["status"],"; questions:",
          [(q["question"],q["status"]) for q in r["by_question"]])
