"""Extract official 2009 planned canton allocations; reconcile with visual cells.

The printed total is a separate observed column, NOT calculated from the
urban/rural values. Planned seats are not final elected representatives.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from scripts.history_ledger import load, sources

VISUAL=Path("research/ro515-visual.json")
OUT=Path("results/ro515-allocations.json")
RAW=Path("data/raw/ro515.pdf")
PAGES=(13,14,15,16,17)
NUMBER_ROW=re.compile(r"(?<!\S)([0-9]+)\s+([0-9]+)\s+([0-9]+)\s+([0-9]+)(?!\S)")
HEADER=re.compile(r"\bTotal\s+concejales\b",re.I)

def extract_pdf(path:Path,expected_hash:str):
    from pypdf import PdfReader
    with path.open("rb") as f:
        if hashlib.file_digest(f,"sha256").hexdigest()!=expected_hash:
            raise ValueError("Wrong RO515 edition")
    reader=PdfReader(path)
    observed=[]
    for page in PAGES:
        text=reader.pages[page-1].extract_text()
        m=HEADER.search(text)
        if not m:raise ValueError(f"No table header on page {page}")
        body=text[m.end():]
        if page==17:
            body,marker,_=body.partition("Dado en la ciudad")
            if not marker:raise ValueError("Missing end marker")
        pos=0
        for m in NUMBER_ROW.finditer(body):
            label=" ".join(body[pos:m.start()].split())
            values=tuple(int(v) for v in m.groups())
            if not label:raise ValueError("Numeric cells without a label")
            observed.append(dict(page=page,label=label,cells=list(values)))
            pos=m.end()
        if body[pos:].strip():raise ValueError(f"Unparsed table tail page {page}")
    return observed

def reconcile(observed,visual):
    """Compare all numerical rows and subtotals; refuse silently truncated tables."""
    if visual["source"]!="ro515" or visual["pages"]!=[*PAGES,35]:
        raise ValueError("Wrong visual transcription")
    out=[];cursor=0;subtotals=[]
    for g in visual["groups"]:
        province=g["province"]
        group=[]
        for expected in g["rows"]:
            if cursor>=len(observed):raise ValueError("Missing row")
            row=observed[cursor];cursor+=1
            label=row["label"];a,u,r,n=row["cells"]
            if [a,u,r,n]!=[1,*expected] or label.endswith("Total"):
                raise ValueError(f"Visual numeric mismatch {province}: {row}")
            # Page 13 has a merged province cell before Chambo in the plain extraction.
            if province=="Chimborazo" and label=="Chimborazo Chambo":
                label="Chambo"
            if not label or u+r!=n or n not in (5,7,9,11,13,15):
                raise ValueError(f"Unexpected canton row {row}")
            group.append(dict(province=province,canton=label,pdf_page=row["page"],
                              mayors=a,urban=u,rural=r,printed_total=n,
                              allocation_stage="planned",census_alignment_reviewed=False))
        if cursor>=len(observed):raise ValueError("Missing subtotal")
        subtotal=observed[cursor];cursor+=1
        calc=[len(group),*[sum(r[k] for r in group) for k in ("urban","rural","printed_total")]]
        if not subtotal["label"].endswith("Total") or subtotal["cells"]!=g["subtotal"] or calc!=g["subtotal"]:
            raise ValueError(f"Subtotal mismatch: {province} {subtotal} {calc}")
        subtotals.append(dict(province=province,pdf_page=subtotal["page"],printed=g["subtotal"],computed=calc))
        out.extend(group)
    if cursor!=len(observed):raise ValueError("Extra table rows")
    national=[len(out),*[sum(r[k] for r in out) for k in ("urban","rural","printed_total")]]
    if national!=visual["national"]:raise ValueError("National sum mismatch")
    if len({(r["province"],r["canton"]) for r in out})!=len(out):
        raise ValueError("Duplicate canton within province")
    return out,subtotals,national

def generate():
    visual=load(VISUAL)
    m=sources()["ro515"]
    observed=extract_pdf(RAW,m["sha256"])
    rows,subtotals,national=reconcile(observed,visual)
    # These count observations, not the legal classification of any constituency.
    return dict(source="ro515",sha256=m["sha256"],resolution="PLE-CNE-3-17-12-2008",
        decision="2008-12-17",publication="2009-01-27",stage="planned",
        rows=rows,subtotals=subtotals,national=national,
        numeric_rows_visual_corroborated=len(rows),province_subtotals_corroborated=len(subtotals),
        distribution_by_total=dict(sorted(Counter(str(r["printed_total"]) for r in rows).items())),
        zero_rural_rows=sum(r["rural"]==0 for r in rows),
        one_rural_rows=sum(r["rural"]==1 for r in rows),
        zero_urban_rows=sum(r["urban"]==0 for r in rows),
        complete_for_printed_canton_table=True,legal_coverage_complete=False,
        coverage_note="numeric visual transcript and extraction of same source; names extracted, not independently reviewed; population and later changes unverified")

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--check",action="store_true");a=parser.parse_args()
    result=generate()
    if a.check:
        if load(OUT)!=result:raise SystemExit("Snapshot mismatch")
    else:OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("Rows:",len(result["rows"]),"Subtotals:",len(result["subtotals"]),"National:",result["national"])
    print("Distribution:",result["distribution_by_total"],"zero rural:",result["zero_rural_rows"],"one rural:",result["one_rural_rows"])
if __name__=="__main__":main()
