"""Subdivision pilot: article-specific reviewed original and observed edition candidates."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re

from corpus import MANIFEST, BOUNDARIES, write_json

ARTICLES = (11,120,179,180,181,436,441)
NUM = re.compile(r"^([1-9][0-9]*)\.\s")
NOTE = re.compile(r"^notas?\s*:",re.I)


def uid(article: int, number: int) -> str:
    return f"EC.CRE.2008.ART.{article}.NUM.{number}"


def candidates(data: dict, source: str) -> list[dict]:
    rows=[]
    if source=="cnc":
        for r in data["numeral_candidates"]:
            for a in ARTICLES:
                if r["parent_candidate"]==f"EC.CRE.2008.ART.{a}":
                    rows.append(dict(source=source,uid=uid(a,r["number"]),page=r["page"],
                                     line=r["geometric_line"],coordinate_type="geometric",
                                     status="observed"))
        return rows
    labels={(r["page"],r["line"]):r["uid"] for r in data["labels"]}
    current=None
    for p,text in enumerate(data["pages"],1):
        for line,raw in enumerate(text.splitlines(),1):
            s=raw.strip()
            if (p,line) in labels:
                current=next((a for a in ARTICLES if labels[p,line]==f"EC.CRE.2008.ART.{a}"),None)
            elif s in BOUNDARIES or NOTE.match(s):
                current=None
            if current is not None and (m:=NUM.match(s)):
                rows.append(dict(source=source,uid=uid(current,int(m[1])),page=p,line=line,
                                 coordinate_type="physical",status="observed"))
    return rows


def generate():
    sources={s["id"]:s for s in json.loads(MANIFEST.read_text(encoding="utf-8"))}
    review=json.loads(Path("research/subdivision-original-review.json").read_text(encoding="utf-8"))
    if review["sha256"]!=sources["ro449"]["sha256"]:
        raise ValueError("Original edition mismatch")
    rows=[]
    for a in review["articles"]:
        if not a["complete_top_level_numerals"] or a["article"] not in ARTICLES:
            raise ValueError("Fuera del ámbito revisado")
        for group in a["groups"]:
            for n in group["numerals"]:
                rows.append(dict(source="ro449",uid=uid(a["article"],n),
                                 page=group["page"],line=None,coordinate_type="visual",
                                 status="confirmed"))
    for src in ("cnc","presidencia","defensoria"):
        filename="cnc-geometric" if src=="cnc" else src
        d=json.loads(Path(f"data/normalized/{filename}.json").read_text(encoding="utf-8"))
        if d["sha256"]!=sources[src]["sha256"]:
            raise ValueError("Edition mismatch")
        rows.extend(candidates(d,src))
    for r in rows:
        r["sha256"]=sources[r["source"]]["sha256"]
        r["version_key"]=r["sha256"] + ":" + r["uid"]
    if len({(r["source"],r["uid"]) for r in rows})!=len(rows):
        raise ValueError("Duplicate candidate ID in pilot")
    observed={(r["source"],r["uid"]):r for r in rows}
    links=[]
    for ref in json.loads(Path("results/reference-extended.json").read_text(encoding="utf-8")):
        if not ref["numerals"]:
            continue
        if len(ref["articles"])!=1 or ref["literal"] is not None:
            raise ValueError("Ambiguous reference")
        for n in ref["numerals"]:
            target=uid(ref["articles"][0],n)
            row=observed.get((ref["source"],target))
            links.append(dict(source=ref["source"],sha256=ref["sha256"],page=ref["page"],
                              line=ref["first_line"],origin_candidate=ref["nearest_label"],
                              target=target,context=ref["context"],
                              target_status=row["status"] if row else "unknown",
                              target_page=row["page"] if row else None,
                              original_label_confirmed=("ro449",target) in observed,
                              legal_status="unresolved"))
    return rows,links


def main(check: bool):
    rows,links=generate()
    for name,data in (("subdivision-pilot",rows),("subdivision-reference-pilot",links)):
        p=Path("results")/(name+".json")
        if check:
            if json.loads(p.read_text(encoding="utf-8"))!=data:
                raise SystemExit("Snapshot mismatch: "+name)
        else:
            write_json(p,data)
    from collections import Counter
    print("SUBDIVISIONS",Counter(r["source"] for r in rows))
    print("REFERENCES",len(links),Counter(r["target_status"] for r in links),
          Counter(r["context"] for r in links))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--check",action="store_true")
    main(p.parse_args().check)
