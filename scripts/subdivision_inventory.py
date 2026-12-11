"""Full-article candidate inventory and hash-bound reviewed label additions.

No candidate count establishes legal absence or current validity. Original
review completeness applies to one immediate sibling group, one publication.
"""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
from scripts.history_ledger import load
from scripts.corpus import MANIFEST, acquire, extract
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scan_extended import blocks

FACTS=Path("research/subdivision-expansion.json")
OUT=Path("results/subdivision-inventory.json")
NUM=re.compile(r"^\s*([1-9][0-9]*)\.\s")
SOURCES=("cnc","presidencia","defensoria")
def uid(n):return f"EC.CRE.2008.ART.{n}"
def pathkey(parent):
    return tuple((k,n) for k,n in parent)

def original_groups(facts,src):
    prior=load("research/subdivision-original-review.json")
    if facts["sha256"]!=src["ro449"]["sha256"] or prior["sha256"]!=facts["sha256"]:
        raise ValueError("Wrong original edition")
    groups=[]
    for a in prior["articles"]:
        if not a["complete_top_level_numerals"]:raise ValueError("Incomplete prior review")
        groups.append(dict(article=a["article"],kind="NUM",parent=[],complete=True,
            groups=[dict(page=g["page"],ordinals=g["numerals"]) for g in a["groups"]]))
    groups.extend(facts["groups"])
    keys=set()
    for g in groups:
        key=(uid(g["article"]),pathkey(g["parent"]),g["kind"])
        nums=[n for p in g["groups"] for n in p["ordinals"]]
        if (key in keys or g["complete"] is not True or
            g["kind"] not in ("NUM","LIT") or any(k not in ("NUM","LIT","PAR") or type(n) is not int or n<=0 for k,n in g["parent"]) or
            any(type(n) is not int or n<=0 for n in nums) or len(set(nums))!=len(nums) or
            any(not 1<=p["page"]<=src["ro449"]["paginas"] for p in g["groups"])):
            raise ValueError("Invalid reviewed group")
        keys.add(key)
    return groups

def classify(groups,source,root,parent,kind,ordinal):
    if source!="ro449" or kind not in ("NUM","LIT","PAR") or type(ordinal) is not int or ordinal<=0:
        return "unknown"
    if any(k not in ("NUM","LIT","PAR") or type(n) is not int or n<=0 for k,n in parent):
        return "unknown"
    found=[g for g in groups if uid(g["article"])==root and
        pathkey(g["parent"])==pathkey(parent) and g["kind"]==kind and g["complete"] is True]
    if len(found)!=1:return "unknown"
    return "confirmed" if any(ordinal in p["ordinals"] for p in found[0]["groups"]) else "absent"

def scan(name,d):
    entries=extract(d["pages"],d["sha256"])
    roots={e.uid:[] for e in entries}
    positions={}
    for b in blocks(d["pages"],entries):
        if b.nearest_label is None:continue
        for j,l in enumerate(b.lines):
            pos=(b.page,b.first_line+j)
            if pos in positions:raise ValueError("Duplicate coordinates")
            positions[pos]=(b.nearest_label,b.context,l)
            if b.context=="marked_note":continue
            if m:=NUM.match(l):
                roots[b.nearest_label].append(dict(number=int(m[1]),page=pos[0],line=pos[1],status="observed"))
    if len(roots)!=474:raise ValueError("Incomplete root labels")
    return roots,positions

def apply_patches(name,roots,positions,patches,groups):
    out={k:list(v) for k,v in roots.items()}
    added=[]
    for p in patches:
        if p["source"]!=name:continue
        root=uid(p["article"]);pos=(p["page"],p["line"])
        origin,context,line=positions[pos]
        expected_context="marked_note" if p["reason"]=="resumption_after_editorial_note" else "unclassified"
        if origin!=root or context!=expected_context or not line.startswith(p["before"]+" "):
            raise ValueError("Reviewed span mismatch")
        if any(x["number"]==p["number"] for x in out[root]):raise ValueError("Patch duplicates candidate")
        if p["reason"]=="resumption_after_editorial_note":
            note=positions[(p["page"],p["note_start_line"])]
            if note[0]!=root or note[2].strip()!="Nota:":raise ValueError("Note anchor changed")
        if not any(g["article"]==p["article"] and not g["parent"] and g["kind"]=="NUM" and
            any(x["page"]==p["original_page"] and p["number"] in x["ordinals"] for x in g["groups"]) for g in groups):
            raise ValueError("Missing original label evidence")
        rec=dict(number=p["number"],page=pos[0],line=pos[1],status="reviewed_label_addition",
                 reason=p["reason"],original_page=p["original_page"],span_sha256=sha256(line.encode()).hexdigest())
        out[root].append(rec);added.append(dict(source=name,root=root,**rec))
    for v in out.values():v.sort(key=lambda r:(r["page"],r["line"]))
    return out,added

def summarize(raw,reviewed,groups,src,added):
    keys=list(raw["cnc"])
    if any(set(raw[s])!=set(keys) or set(reviewed[s])!=set(keys) for s in SOURCES):raise ValueError("Root mismatch")
    rows=[]
    for root in keys:
        before={s:[x["number"] for x in raw[s][root]] for s in SOURCES}
        after={s:[x["number"] for x in reviewed[s][root]] for s in SOURCES}
        same_before=all(before[s]==before["cnc"] for s in SOURCES)
        same_after=all(after[s]==after["cnc"] for s in SOURCES)
        rows.append(dict(root=root,raw=before,observations={s:reviewed[s][root] for s in SOURCES},
            same_before=same_before,same_after=same_after,
            legal_status="unresolved",complete_for_consolidations=False))
    return dict(coverage_complete=False,roots=len(rows),source_hashes={k:src[k]["sha256"] for k in (*SOURCES,"ro449")},
        source_counts={s:dict(raw=sum(len(v) for v in raw[s].values()),
                              projected=sum(len(v) for v in reviewed[s].values())) for s in SOURCES},
        raw_disagreements=sum(not x["same_before"] for x in rows),
        projected_disagreements=sum(not x["same_after"] for x in rows),
        reviewed_additions=added,
        original_review=dict(groups=groups,top_level_groups=sum(not g["parent"] for g in groups),
            top_level_labels=sum(len(p["ordinals"]) for g in groups if not g["parent"] for p in g["groups"]),
            nested_groups=sum(bool(g["parent"]) for g in groups),
            nested_labels=sum(len(p["ordinals"]) for g in groups if g["parent"] for p in g["groups"])),
        rows=rows)

def generate():
    src={s["id"]:s for s in load(MANIFEST)}
    facts=load(FACTS);groups=original_groups(facts,src)
    acquire(src["ro449"],False)
    raw={};reviewed={};added=[]
    for name in SOURCES:
        acquire(src[name],False)
        d=load(Path("data/normalized")/(("cnc-geometric" if name=="cnc" else name)+".json"))
        if d["sha256"]!=src[name]["sha256"] or len(d["pages"])!=src[name]["paginas"]:raise ValueError("Cache edition mismatch")
        raw[name],positions=scan(name,d)
        reviewed[name],new=apply_patches(name,raw[name],positions,facts["patches"],groups)
        added+=new
    return summarize(raw,reviewed,groups,src,added)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--check",action="store_true");a=p.parse_args()
    r=generate()
    if a.check:
        if load(OUT)!=r:raise SystemExit("Snapshot mismatch")
    else:OUT.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print({k:r[k] for k in ("roots","source_counts","raw_disagreements","projected_disagreements")})
    print({k:v for k,v in r["original_review"].items() if k!="groups"})
