"""Historical apportionment evidence and a non-normative conservation policy."""
from __future__ import annotations
import argparse
from collections import Counter
from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import re
from scripts.history_ledger import load,sources
from scripts.apportionment_2009 import TOTALS,POLICIES,independent,nearest
from scripts.ro515_table import OUT as ALLOCATIONS

FACTS=Path("research/apportionment-census-2009.json")
OUT=Path("results/apportionment-census-2009.json")

def clamp(n,x):
    if type(n) is not int or type(x) is not int or n<2 or x<0:
        raise ValueError("Invalid feasible interval")
    return min(n-1,max(1,x))

def balanced(n,x):
    r=clamp(n,x)
    return n-r,r

def compare_case(case,allocations,source_index):
    u,r,p,f=(case[k] for k in ("urban","rural","total","periphery"))
    if any(type(x) is not int for x in (u,r,p,f)) or not (0<f<r and u>0 and u+r==p):
        raise ValueError("Census figures inconsistent")
    found=[row for row in allocations["rows"] if (row["province"],row["canton"])==(case["province"],case["canton"])]
    if len(found)!=1:raise ValueError("Canton identity not unique")
    row=found[0]
    official=(row["urban"],row["rural"],row["printed_total"])
    if list(official)!=case["planned"] or row["pdf_page"]!=case["ro515_page"]:
        raise ValueError("Planned allocation mismatch")
    n=official[2]
    result=[]
    for label,urban,rural in (("census_area",u,r),("periphery_reassigned_to_urban",u+f,r-f)):
        quotas=[Fraction(n*urban,p),Fraction(n*rural,p)]
        raw=sorted({independent(n,urban,rural,b,c) for b,c in POLICIES})
        repaired=sorted({balanced(n,a[1]) for a in raw})
        result.append(dict(scenario=label,urban=urban,rural=rural,
            quota_urban=[quotas[0].numerator,quotas[0].denominator],
            quota_rural=[quotas[1].numerator,quotas[1].denominator],
            independent_allocations=[list(x) for x in raw],
            independent_totals=sorted({sum(x) for x in raw}),
            official_in_independent=official[:2] in raw,
            conserving_alternatives=[list(x) for x in repaired],
            official_in_conserving=official[:2] in repaired,
            legal_mapping_reviewed=False))
    return dict(province=case["province"],canton=case["canton"],
        census_source=case["census"],census_sha256=source_index[case["census"]]["sha256"],
        census_page=1,census_total=p,census_periphery=f,planned=list(official),
        allocation_page=row["pdf_page"],scenarios=result,
        exact_cne_population_input_recovered=False,legal_status="unresolved")

def grid(bound=100):
    count=0; disagreement=0
    for n,p in product(TOTALS,range(2,bound+1)):
        for r in range(1,p):
            u=p-r
            # Exact rational absolute error objective on the rural component.
            optimum=min(abs(p*y-n*r) for y in range(1,n))
            for b,c in POLICIES:
                raw=independent(n,u,r,b,c)
                a,d=balanced(n,raw[1])
                if not (a>=1 and d>=1 and a+d==n):raise AssertionError("Conservation")
                if sum(raw)==n and (a,d)!=raw:raise AssertionError("Agreement changed")
                if abs(p*d-n*r)!=optimum:raise AssertionError("Not closest feasible quota")
                disagreement+=int((a,d)!=raw)
                count+=1
    return dict(population_bound=bound,scenarios=count,changed_allocations=disagreement,
                all_feasible=True,all_closest_rural=True,all_already_conserving_preserved=True)

def generate():
    f=load(FACTS);a=load(ALLOCATIONS);src=sources()
    if a["sha256"]!=src["ro515"]["sha256"]:raise ValueError("Allocation source hash mismatch")
    cases=[compare_case(c,a,src) for c in f["cases"]]
    planned=a["national"]
    other=f["sources"]["cne_retrospective"]
    july=f["sources"]["cne_july"]
    if [july["urban"],july["rural"]]!=planned[1:3]:raise ValueError("July figures changed")
    return dict(cutoff=f["cutoff"],coverage_complete=False,certified_legal_error=False,
        comparisons=cases,
        planned_national=planned,
        retrospective_delta=[other["urban"]-planned[1],other["rural"]-planned[2],
                             other["urban"]+other["rural"]-planned[3]],
        retrospective_evidence=other,contemporaneous_evidence=july,
        grid=grid(),limitations=f["limitations"])

def check_local_census():
    """Independent text check of the visual values, requiring local hash-bound PDFs."""
    from hashlib import file_digest
    from pypdf import PdfReader
    f=load(FACTS);src=sources()
    for c in f["cases"]:
        p=Path("data/raw")/(c["census"]+".pdf")
        with p.open("rb") as stream:
            if file_digest(stream,"sha256").hexdigest()!=src[c["census"]]["sha256"]:raise ValueError("Wrong census PDF")
        lines=PdfReader(p).pages[0].extract_text().splitlines()
        for label,field in (("TOTAL","total"),("URBANA","urban"),("RURAL","rural"),("PERIFERIA","periphery")):
            matches=[re.match(r"^"+label+r"\s+([0-9.]+)\s+",line.strip()) for line in lines]
            values=[int(m[1].replace(".","")) for m in matches if m]
            if not values or set(values)!={c[field]}:raise ValueError("Census numeric mismatch")

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check",action="store_true");p.add_argument("--check-local",action="store_true");a=p.parse_args()
    if a.check_local:check_local_census()
    r=generate()
    if a.check:
        if load(OUT)!=r:raise SystemExit("Snapshot mismatch")
    else:OUT.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("Census comparisons",len(r["comparisons"]), "national delta",r["retrospective_delta"],"grid",r["grid"])
    for c in r["comparisons"]:print(c["canton"],[(s["scenario"],s["independent_allocations"],s["official_in_independent"]) for s in c["scenarios"]])
