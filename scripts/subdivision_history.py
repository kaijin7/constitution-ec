"""Documentary subdivision history; no legal-version inference."""
from __future__ import annotations
import argparse,json
from pathlib import Path
from collections import Counter
from scripts.history_ledger import load,sources,related,ROOT,OUT as LEDGER
from scripts.subdivision_inventory import OUT as INVENTORY

FACTS=Path("research/subdivision-history-2011.json")
OUT=Path("results/subdivision-history-2011.json")
def key(root,parent,kind):return (root,tuple(map(tuple,parent)),kind)
def full(root,parent):
    return root+"".join(f".{k}.{n}" for k,n in parent)
def ordinals(g):return [n for p in g["groups"] for n in p["ordinals"]]

def validate_group(g,src):
    if g["source"] not in ("ro449","ro490") or not ROOT.fullmatch(full(g["root"],g["parent"])):
        raise ValueError("Invalid documentary identity")
    if type(g["complete"]) is not bool or g["kind"] not in ("NUM","PAR","LIT"):
        raise ValueError("Invalid group")
    for p in g["groups"]:
        if type(p["page"]) is not int or not 1<=p["page"]<=src[g["source"]].get("paginas",src[g["source"]].get("pages")):
            raise ValueError("Invalid locator")
    xs=ordinals(g)
    if len(xs)!=len(set(xs)) or any(type(n) is not int or n<=0 for n in xs):
        raise ValueError("Invalid ordinals")
    return dict(g,sha256=src[g["source"]]["sha256"])

def status(groups,source,root,parent,kind,n):
    if type(n) is not int or n<=0:return "unknown"
    if any(k not in ("NUM","PAR","LIT") or type(i) is not int or i<=0 for k,i in parent):
        return "unknown"
    found=[g for g in groups if g["source"]==source and key(g["root"],g["parent"],g["kind"])==key(root,parent,kind)]
    if len(found)!=1:return "unknown"
    g=found[0]
    if n in ordinals(g):
        return "confirmed_label" if g["complete"] else "express_amendment_target"
    return "absent_in_reviewed_group" if g["complete"] else "unknown"

def generate():
    src=sources();f=load(FACTS);inv=load(INVENTORY);ledger=load(LEDGER)
    groups=[dict(g,root=f"EC.CRE.2008.ART.{g['article']}",source="ro449") for g in inv["original_review"]["groups"]]
    groups=[validate_group(g,src) for g in groups+f["groups"]]
    keys=[(g["source"],key(g["root"],g["parent"],g["kind"])) for g in groups]
    if len(keys)!=len(set(keys)):raise ValueError("Duplicate group")
    index=dict(zip(keys,groups))
    observations=[]
    for g in groups:
        if g["source"]!="ro449":continue
        for page in g["groups"]:
            for n in page["ordinals"]:
                target=full(g["root"],g["parent"]+[[g["kind"],n]])
                ops=[dict(id=o["id"],event=o["event"],precision=o["precision"],operation=o["operation"],status=o["status"])
                     for o in ledger["operations"] if related(target,o["target"])]
                observations.append(dict(target=target,source="ro449",page=page["page"],sha256=g["sha256"],
                    related_operations=ops,legal_version=None,coverage_complete=False))
    if len({o["target"] for o in observations})!=len(observations):raise ValueError("Duplicate original path")
    comparisons=[]
    for c in f["comparisons"]:
        k=key(c["root"],c["parent"],c["kind"])
        a,b=index[("ro449",k)],index[("ro490",k)]
        aa,bb=ordinals(a),ordinals(b)
        path=full(c["root"],c["parent"])
        ops=[o["id"] for o in ledger["operations"] if o["event"]==c["event"] and o["operation"]==c["operation"] and related(path,o["target"])]
        if not ops:raise ValueError("Missing ledger operation")
        comparisons.append(dict(c,original=aa,annex=bb,original_complete=a["complete"],annex_complete=b["complete"],
            same_complete_labels=aa==bb if a["complete"] and b["complete"] else None,
            newly_listed=sorted(set(bb)-set(aa)) if a["complete"] else None,
            no_longer_listed=sorted(set(aa)-set(bb)) if b["complete"] else None,
            ledger_operations=ops,legal_version=None,semantic_equivalence=None))
    hist=load("research/referendum-2011.json")
    if [[q[k] for k in ("yes","no","blank","null")] for q in hist["questions"]]!=f["controls"]["vote_tables"]["counts"]:
        raise ValueError("Ballot table mismatch")
    return dict(cutoff=f["cutoff"],scope="documentary groups and listed structural overlaps only",groups=groups,
                original_observations=observations,
                original_paths=len(observations),
                original_paths_with_listed_overlap=sum(bool(o["related_operations"]) for o in observations),
                overlap_by_event=dict(Counter(e for o in observations for e in set(x["event"] for x in o["related_operations"]))),
                comparisons=comparisons,controls=f["controls"],legal_boundary=hist["legal_boundary"],coverage_complete=False,
                certified_legal_error=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--check",action="store_true");a=p.parse_args()
    r=generate()
    if a.check:
        if load(OUT)!=r:raise SystemExit("Snapshot mismatch")
    else:OUT.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("Original paths",r["original_paths"],"with listed overlap",r["original_paths_with_listed_overlap"],r["overlap_by_event"])
    for c in r["comparisons"]:print(c["root"],c["parent"],c["kind"],c["same_complete_labels"],c["newly_listed"],c["no_longer_listed"])
