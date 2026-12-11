"""Cross-edition observations, historical amendment routes and scoped competence controls."""
from __future__ import annotations
import argparse,json,re
from collections import Counter
from pathlib import Path
from scripts.history_ledger import load,sources,OUT as LEDGER
from scripts.subdivision_inventory import OUT as INVENTORY
from scripts.subdivision_history import OUT as HISTORY
from scripts.corpus import extract,acquire,MANIFEST
from scripts.scan_extended import blocks

FACTS=Path("research/competence-history.json")
OUT=Path("results/competence-history.json")
ANNOTATED=re.compile(r"^\s*([1-9][0-9]*)\.-\s")

def annotated_candidates(source,pages,fp):
    out=[]
    for b in blocks(pages,extract(pages,fp)):
        if b.nearest_label is None:continue
        for j,line in enumerate(b.lines):
            m=ANNOTATED.match(line)
            if m:
                out.append(dict(source=source,page=b.page,line=b.first_line+j,
                    root=b.nearest_label,number=int(m[1]),context=b.context,
                    span_sha256=__import__("hashlib").sha256(line.encode()).hexdigest()))
    return out

def permission(action,authorization):
    if action not in ("plan","build","maintain") or authorization not in ("unknown","granted","denied"):
        raise ValueError("Unknown model input")
    if action=="plan":return "not_expressly_listed"
    return {"unknown":"unknown","granted":"express_condition_met","denied":"express_condition_not_met"}[authorization]

def evidence(src,id,pages):
    s=src[id];limit=s.get("paginas",s.get("pages"))
    if not pages or any(type(p) is not int or not 1<=p<=limit for p in pages):
        raise ValueError("Bad evidence locator")
    return dict(source=id,sha256=s["sha256"],pages=pages)

def generate():
    f=load(FACTS); src=sources(); inv=load(INVENTORY); hist=load(HISTORY); ledger=load(LEDGER)
    cre={s["id"]:s for s in load(MANIFEST)}
    # Read all three caches, retaining older result as restricted grammar snapshot.
    annotations=[]
    for name in ("cnc","presidencia","defensoria"):
        acquire(cre[name],False)
        d=load(Path("data/normalized")/(("cnc-geometric" if name=="cnc" else name)+".json"))
        if d["sha256"]!=src[name]["sha256"] or len(d["pages"])!=cre[name]["paginas"]:
            raise ValueError("Cache edition mismatch")
        annotations+=annotated_candidates(name,d["pages"],d["sha256"])
    expected=[dict(source=x["source"],page=x["page"],line=x["line"],
                  root=f"EC.CRE.2008.ART.{x['article']}",number=x["number"],context="unclassified") for x in f["annotated"]]
    if [{k:v for k,v in r.items() if k!="span_sha256"} for r in annotations]!=expected:
        raise ValueError("Annotated candidates changed; review before promotion")
    by_root={r["root"]:r for r in inv["rows"]}
    orig=[]
    prior={g["root"]:g for g in hist["groups"] if g["source"]=="ro449" and g["kind"]=="NUM" and not g["parent"]}
    for g in f["competence_groups"]:
        root=f"EC.CRE.2008.ART.{g['article']}"
        nums=[n for p in g["groups"] for n in p["ordinals"]]
        if nums!=list(range(1,len(nums)+1)) or not g["complete_top_level_numerals"]:
            raise ValueError("Invalid reviewed group")
        if root in prior:
            if nums!=[n for p in prior[root]["groups"] for n in p["ordinals"]]:
                raise ValueError("Conflicting original review")
        observed={s:[x["number"] for x in by_root[root]["observations"][s]]+
                  [x["number"] for x in annotations if x["root"]==root and x["source"]==s]
                  for s in ("cnc","presidencia","defensoria")}
        orig.append(dict(root=root,original=nums,already_reviewed=root in prior,
             evidence=[evidence(src,"ro449",[p["page"]]) for p in g["groups"]],
             observed=observed,legal_version=None,
             difference="documented_2021_addition" if g["article"]==272 else "none_observed",
             complete_for_consolidations=False))
    add=f["addition"]
    if not any(o["target"]==add["target"] and o["event"]=="2021-272" and o["operation"]=="add" for o in ledger["operations"]):
        raise ValueError("Missing addition in ledger")
    if orig[-1]["observed"]!={"cnc":[1,2,3],"presidencia":[1,2,3,4],"defensoria":[1,2,3,4]}:
        raise ValueError("Unexpected 272 history")
    # Validate each issuing provision, never infer judicial effects from target similarity.
    a=load("research/amendments-2015.json"); b=load("research/referendum-2018.json")
    af=f["amendments"]; instrument=a["instrument"]
    if a["own_clauses"]!=af["own_clauses"] or sorted({x["amendment"] for x in a["amendments"]})!=af["articles"]:
        raise ValueError("Facsimile review mismatch")
    if sorted(x["number"] for x in b["affected_2015"] if x["group"]=="article")!=af["referendum"]:
        raise ValueError("Referendum scope mismatch")
    routes=[]
    for n in af["articles"]:
        provision=instrument+".ART."+str(n)
        initial=[o for o in ledger["operations"] if o["provision"]==provision and o["event"]=="2015-ENM"]
        later=[o for o in ledger["operations"] if o["target"]==provision and o["event"] in ("2018-CC","2018-Q2")]
        event="2018-Q2" if n in af["referendum"] else "2018-CC"
        if len(later)!=1 or later[0]["event"]!=event or not initial:
            raise ValueError("Exact issuing provision route mismatch")
        start="2017-05-24" if n in af["delayed"] else "2015-12-21"
        if any(o["declared_start"]!=start for o in initial):
            raise ValueError("Declared start mismatch")
        routes.append(dict(provision=provision,article=n,targets=[o["target"] for o in initial],
             declared_start=start,termination_route=event,
             termination_trigger="results_publication_reported_by_court" if event=="2018-Q2" else "judgment_notification",
             reported_date=b["results_publication"] if event=="2018-Q2" else af["date_reported_notification"],
             reviewed_start=None,reviewed_end=None,legal_version=None,
             primary_enactment=evidence(src,af["source"],[2 if n<=4 else 3]),
             later_operation=later[0]["id"]))
    if {r["article"] for r in routes if r["termination_route"]=="2018-CC"}!=set(af["court"]):
        raise ValueError("Court partition mismatch")
    clauses=[]
    for suffix in af["own_clauses"]:
        key=instrument+"."+suffix
        later=[o for o in ledger["operations"] if o["target"]==key and o["event"]=="2018-Q2"]
        if bool(later)!=(suffix=="DT.2"):raise ValueError("Own clause scope mismatch")
        clauses.append(dict(provision=key,explicit_referendum_route=bool(later),
             separate_judicial_scope_reviewed=False,legal_end=None))
    counts={s:inv["source_counts"][s]["projected"]+sum(x["source"]==s for x in annotations)
            for s in ("cnc","presidencia","defensoria")}
    new_paths=sum(len(x["original"]) for x in orig if not x["already_reviewed"])
    return dict(cutoff=f["cutoff"],scope="documentary competence chapter and 2015 issuing-instrument routes",
        original_groups=orig,original_paths_added=new_paths,original_paths_total=hist["original_paths"]+new_paths,
        annotated_candidates=annotations,extended_candidate_counts=counts,
        documented_difference=dict(add,evidence=evidence(src,"ro377",add["pages"])),
        amendments=routes,own_clauses=clauses,termination_route_counts=dict(Counter(r["termination_route"] for r in routes)),
        legal_boundary_reviewed=False,coverage_complete=False,certified_legal_error=False,
        competence_controls=f["competence_controls"],
        management_scenarios=[dict(action=a,authorization=b,result=permission(a,b))
            for a in ("plan","build","maintain") for b in ("unknown","granted","denied")])

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--check",action="store_true");a=p.parse_args()
    r=generate()
    if a.check:
        if load(OUT)!=r:raise SystemExit("Snapshot mismatch")
    else:OUT.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("Original paths:",r["original_paths_total"],"added:",r["original_paths_added"],"Candidates:",r["extended_candidate_counts"])
    print("Amendment routes:",r["termination_route_counts"],"own clauses",len(r["own_clauses"]))
