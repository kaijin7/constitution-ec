"""Synthetic input mutation benchmark, independent of corpus-level recall."""
from __future__ import annotations
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
from text_audit import scan
from dependency_audit import audit as dependencies

OUT=Path("results/mutation-benchmark.json")
MATRIX=Path("research/detector-coverage.json")
# The expected outcome classes are fixed before execution; classification
# of actual results is independent of the expected label.
FLAGS={
    "F01":{"absent"},"F02":{"candidate"},"F03":{"candidate"},
    "F04":{"true"},"F05":{"conflict"},"F06":{"true"},"F07":{"repeat"},
    "F08":{"candidate"},"F09":{"candidate"},"F10":{"blocked"},
    "F11":{"leftPriority","rightPriority","sameRank"},"F12":{"omissionCandidate"},
    "F13":{"failed"},"F14":{"candidate"},"F15":{"true"},"F16":{"true"},
    "F17":{"newlyAccepted","newlyRejected"},
}
CLEAN={
    "F01":{"present"},"F02":{"noTemporalFlag","exceptionProtected"},
    "F03":{"noTemporalFlag","exceptionProtected"},"F04":{"false"},
    "F05":{"compatible"},"F06":{"false"},"F07":{"none"},
    "F08":{"noFlag","exceptionProtected"},"F09":{"noFlag","exceptionProtected"},
    "F10":{"reachable"},"F11":{"noConflict"},"F12":{"instrumentFound","notDue","noMandate","implementationPending"},
    "F13":{"passed"},"F14":{"nonHolding","noPattern"},"F15":{"false"},
    "F16":{"false"},"F17":{"unchanged"},
}

def classify(family,value):
    if value=="unknown":return "unknown"
    if value in FLAGS[family]:return "flag"
    if value in CLEAN[family]:return "clean"
    raise ValueError(f"Unmapped outcome {family}: {value}")

def record(id,label,expected,actual,engine):
    family=id.split(":")[0]
    return dict(id=id,family=family,engine=engine,expected_class=label,
                expected_result=expected,actual_result=actual,
                actual_class=classify(family,actual),
                exact_match=expected==actual)

def python_cases():
    def repeat(text):
        pages=["PREÁMBULO\nArt. 1.- "+text+"\nDISPOSICIONES TRANSITORIAS\nRÉGIMEN DE TRANSICIÓN\nArt. 1.- texto\nDISPOSICIÓN FINAL"]
        return "repeat" if scan("synthetic","synthetic",pages) else "none"
    def closure(g,seeds,complete):
        r=dependencies(g,seeds,complete)
        return "unknown" if r["status"]=="unknown" else "blocked" if r["blocked"] else "reachable"
    return [
        record("F07:single","clean","none",repeat("la ley"),"python"),
        record("F07:repeat","flag","repeat",repeat("la la ley"),"python"),
        record("F07:punctuation","clean","none",repeat("ley, ley"),"python"),
        record("F10:acyclic","clean","reachable",closure({1:[],2:[1]},[],True),"python"),
        record("F10:cycle","flag","blocked",closure({1:[2],2:[1]},[],True),"python"),
        record("F10:seeded","clean","reachable",closure({1:[2],2:[1]},[1],True),"python"),
        record("F10:incomplete","unknown","unknown",closure({1:[2],2:[1]},[],False),"python"),
    ]

def metrics(rows):
    labeled=[r for r in rows if r["expected_class"]!="unknown"]
    tp=sum(r["expected_class"]=="flag" and r["actual_class"]=="flag" for r in labeled)
    fp=sum(r["expected_class"]=="clean" and r["actual_class"]=="flag" for r in labeled)
    fn=sum(r["expected_class"]=="flag" and r["actual_class"]!="flag" for r in labeled)
    tn=sum(r["expected_class"]=="clean" and r["actual_class"]=="clean" for r in labeled)
    abstentions=sum(r["actual_class"]=="unknown" for r in labeled)
    unknown=[r for r in rows if r["expected_class"]=="unknown"]
    def div(a,b):return a/b if b else None
    return dict(cases=len(rows),exact_matches=sum(r["exact_match"] for r in rows),
                tp=tp,fp=fp,fn=fn,tn=tn,labeled_abstentions=abstentions,
                precision=div(tp,tp+fp),recall=div(tp,tp+fn),f1=div(2*tp,2*tp+fp+fn),
                unknown_controls=len(unknown),unknown_preserved=sum(r["actual_class"]=="unknown" for r in unknown))

def generate():
    out=subprocess.check_output(["lake","env","lean","benchmarks/MutationBenchmark.lean"],encoding="utf-8")
    rows=[]
    for line in out.splitlines():
        if not line.strip():continue
        id,label,expected,actual=line.strip().split("|")
        rows.append(record(id,label,expected,actual.rsplit(".",1)[-1],"lean_eval"))
    rows.extend(python_cases())
    rows.sort(key=lambda r:r["id"])
    if len({r["id"] for r in rows})!=len(rows) or {r["family"] for r in rows}!=set(FLAGS):
        raise ValueError("Incomplete or duplicated benchmark")
    matrix=json.loads(MATRIX.read_text(encoding="utf-8"))
    if {r["id"] for r in matrix}!=set(FLAGS) or len(matrix)!=17:
        raise ValueError("Incomplete coverage matrix")
    for r in matrix:
        for field in ("module","evidence"):
            if r[field] is not None and not Path(r[field]).is_file():
                raise ValueError("Missing matrix evidence")
    return dict(scope="synthetic_input_mutations_not_corpus_recall",
                coverage_complete=False,rows=rows,overall=metrics(rows),
                families={f:metrics([r for r in rows if r["family"]==f]) for f in sorted(FLAGS)},
                coverage_grades=dict(Counter(r["grade"] for r in matrix)))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--check",action="store_true");a=p.parse_args()
    r=generate()
    if a.check:
        if json.loads(OUT.read_text(encoding="utf-8"))!=r:raise SystemExit("Snapshot mismatch")
    else:OUT.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(json.dumps(r["overall"],ensure_ascii=False))
    if r["overall"]["exact_matches"]!=r["overall"]["cases"]:raise SystemExit("Benchmark mismatch")
