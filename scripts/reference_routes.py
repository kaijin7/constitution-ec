"""Qualified list and subdivision discovery; separate from earlier snapshots.

A lexical path is a candidate, not a canonical legal identity. Never emit an
incomplete list as a set of resolved references.
"""
from __future__ import annotations
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from corpus import MANIFEST, acquire, extract
from scan_extended import blocks, constitutional_candidate

OUT=Path("results/reference-routes.json")
ORDINALS={"primero":1,"primer":1,"segundo":2,"tercero":3,"tercer":3,"cuarto":4,
          "quinto":5,"sexto":6,"séptimo":7,"septimo":7,"octavo":8,"noveno":9,
          "décimo":10,"decimo":10}
ORD="|".join(sorted(ORDINALS,key=len,reverse=True))
NUM=r"[1-9][0-9]*"
SUFFIX=r"(?:[-–]\s*[A-Za-z]|bis\b|ter\b|qu[aá]ter\b)"
ITEM=re.compile(r"(?P<article>"+NUM+r")(?![0-9])"
    r"(?:\s*(?P<suffix>"+SUFFIX+r"))?"
    r"(?:\s*,?\s+(?:(?P<kind>numeral|num\.|inciso)\s+(?P<part>"+NUM+"|"+ORD+r")\b"
    r"|(?P<ordinal>"+ORD+r")\s+(?P<ordkind>inciso|numeral)\b))?",re.I)
SEP=re.compile(r"\s*(?:[,;]\s*(?:(?:y|e)\s*,?\s+)?|(?:y|e)\s+)\s*",re.I)
LIST=re.compile(r"\b(?:art[ií]culos|arts\.)\s+",re.I)
SCOPE=re.compile(r"\s+de\s+(?:esta|la)\s+constituci[oó]n\b",re.I)
PREFIX=re.compile(r"\b(?:(?P<kind>numeral|inciso|literal)\s+(?P<part>"+NUM+"|"+ORD+r"|[a-z]\))"
    r"|(?P<ordinal>"+ORD+r")\s+(?P<ordkind>inciso|numeral))\s+del\s+(?:art[ií]culo|art\.)\s+",re.I)
INSTRUMENT=re.compile(r"\bLey\s+Org[aá]nica\s+de\s+Elecciones\b",re.I)

def subdivision(kind,part):
    k=kind.lower()
    p=part.lower()
    if k=="literal":
        if not re.fullmatch(r"[a-z]\)",p):
            raise ValueError("Invalid literal")
        return dict(kind="LIT",value=p[:-1])
    if not p.isdecimal() and p not in ORDINALS:
        raise ValueError("Invalid numeral or paragraph ordinal")
    n=int(p) if p.isdecimal() else ORDINALS[p]
    return dict(kind="PAR" if k=="inciso" else "NUM",value=n)

def read_item(m):
    kind=m["kind"] or m["ordkind"]
    part=m["part"] or m["ordinal"]
    suffix=m["suffix"]
    return dict(article=int(m["article"]),
                suffix="".join(suffix.lower().split()) if suffix else None,
                path=[subdivision(kind,part)] if kind else [])

def parse_list(text,start):
    """Accept only complete qualified lists in this restricted grammar."""
    pos=start
    items=[]
    for _ in range(32):
        m=ITEM.match(text,pos)
        if m is None:return None
        try:items.append(read_item(m))
        except ValueError:return None
        pos=m.end()
        scope=SCOPE.match(text,pos)
        if scope:
            if len(items)<2:return None
            return items,scope.end(),constitutional_candidate(text[scope.end():])
        sep=SEP.match(text,pos)
        if sep is None:return None
        pos=sep.end()
    return None

def parse_prefixed(text,m):
    item=ITEM.match(text,m.end())
    if item is None:return None
    try:target=read_item(item)
    except ValueError:return None
    # Two different subdivision clauses are not guessed into one path.
    if target["path"]:return None
    scope=SCOPE.match(text,item.end())
    if scope is None:return None
    try:target["path"]=[subdivision(m["kind"] or m["ordkind"],m["part"] or m["ordinal"])]
    except ValueError:return None
    return [target],scope.end(),constitutional_candidate(text[scope.end():])

def scan(source,fp,pages,coordinate_type):
    rows=[]
    for b in blocks(pages,extract(pages,fp)):
        if b.nearest_label is None:continue
        text="\n".join(b.lines)
        def add(m,end,kind,targets,qualifier,instrument=None):
            line,col=b.position(m.start())
            last,endcol=b.position(end-1)
            if last-line>5:return
            rows.append(dict(source=source,sha256=fp,coordinate_type=coordinate_type,
              page=b.page,first_line=line,column=col,last_line=last,end_column=endcol,
              origin_candidate=b.nearest_label,context=b.context,kind=kind,
              targets=targets,qualifier=qualifier,instrument_candidate=instrument,
              span_sha256=sha256(text[m.start():end].encode()).hexdigest(),
              resolved=False,legal_status="unresolved"))
        for m in LIST.finditer(text):
            result=parse_list(text,m.end())
            if result:
                targets,end,domestic=result
                qualified="constitutional_candidate" if domestic else "qualified_unresolved"
                add(m,end,"qualified_article_list",targets,qualified)
            else:
                # Store the prefix but do not create any targets from partial syntax.
                kind="unparsed_article_list" if re.match(r"[0-9]",text[m.end():]) else "generic_article_mention"
                add(m,m.end(),kind,[],None)
        for m in PREFIX.finditer(text):
            result=parse_prefixed(text,m)
            if result:
                targets,end,domestic=result
                add(m,end,"prefixed_subdivision",targets,
                    "constitutional_candidate" if domestic else "qualified_unresolved")
            else:
                add(m,m.end(),"unparsed_subdivision",[],None)
        for m in INSTRUMENT.finditer(text):
            add(m,m.end(),"instrument_mention",[],None,"RO117-2000-07-11")
    return sorted(rows,key=lambda r:(r["page"],r["first_line"],r["column"],r["kind"]))

def generate():
    rows=[]
    for s in json.loads(MANIFEST.read_text(encoding="utf-8")):
        if s["id"]=="ro449":continue
        acquire(s,False)
        geom=s["id"]=="cnc"
        d=json.loads(Path("data/normalized",("cnc-geometric" if geom else s["id"])+".json").read_text(encoding="utf-8"))
        if d["sha256"]!=s["sha256"] or len(d["pages"])!=s["paginas"]:raise ValueError("Cache edition mismatch")
        rows.extend(scan(s["id"],s["sha256"],d["pages"],"geometric" if geom else "physical"))
    keys=[(r["source"],r["page"],r["first_line"],r["column"],r["kind"]) for r in rows]
    if len(set(keys))!=len(keys):raise ValueError("Duplicate observation")
    return dict(coverage_complete=False,rows=rows,by_kind=dict(Counter(r["kind"] for r in rows)),
            by_context=dict(Counter(r["context"] for r in rows)),
            by_source=dict(Counter(r["source"] for r in rows)))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--check",action="store_true");a=p.parse_args()
    result=generate()
    if a.check:
        if json.loads(OUT.read_text(encoding="utf-8"))!=result:raise SystemExit("Snapshot mismatch")
    else:OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print({k:v for k,v in result.items() if k!="rows"})
    for r in result["rows"]:
        if r["source"]=="presidencia" and r["kind"]!="instrument_mention":
            print(r["page"],r["kind"],r["targets"])
