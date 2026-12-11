"""Conservative reference discovery; never promotes lexical matches into edges."""
from __future__ import annotations
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from corpus import MANIFEST, acquire, extract, LABEL
from scan_extended import blocks, constitutional_candidate

OUT=Path("results/reference-discovery.json")
MENTION=re.compile(r"\b(?:art[ií]culos?|arts?\.)\s*([0-9]+)(?:\s*([-–]\s*[a-z]|bis\b|ter\b|qu[aá]ter\b))?",re.I)
RELATIVE=re.compile(r"\b(?:art[ií]culo|numeral|inciso|literal|p[aá]rrafo|disposici[oó]n)\s+(?:anterior|siguiente|precedente)\b|\b(?:este|esta)\s+(?:art[ií]culo|numeral|inciso|disposici[oó]n)\b",re.I)
EXTERNALS={
    "municipal":re.compile(r"^\s+de\s+la\s+ley\s+org[aá]nica\s+de\s+r[eé]gimen\s+municipal\b",re.I),
    "electoral_spending":re.compile(r"^\s+de\s+la\s+ley\s+org[aá]nica\s+del?\s+control\s+del?\s+gasto\s+electoral\s+y\s+de\s+la\s+propaganda\s+electoral\b",re.I),
}
CONSTITUTION=re.compile(r"^\s+de\s+(?:esta|la)\s+constituci[oó]n\b",re.I)
EXTERNAL=re.compile(r"^\s+de\s+(?:la|el)\s+(?:ley|c[oó]digo|enmienda|reglamento|decreto)\b",re.I)

def scan(source,fp,pages,coordinate_type):
    rows=[]
    entries=extract(pages,fp)
    positions={(e.page,e.line):e for e in entries}
    for b in blocks(pages,entries):
        if b.nearest_label is None: continue
        text="\n".join(b.lines)
        for pattern in (MENTION,RELATIVE):
            for m in pattern.finditer(text):
                line,col=b.position(m.start())
                # Reject precisely the leading article label, not body citations.
                if (b.page,line) in positions and col==len(b.lines[line-b.first_line])-len(b.lines[line-b.first_line].lstrip())+1:
                    if LABEL.match(b.lines[line-b.first_line].strip()):continue
                end=m.end()
                label=None
                number=None
                suffix=None
                if pattern is RELATIVE:
                    kind="relative_unresolved"
                else:
                    number=int(m[1]);suffix="".join(m[2].split()).lower() if m[2] else None
                    tail=text[end:]
                    kind="unqualified"
                    if suffix:
                        kind="suffix_unresolved"
                    else:
                        for name,rx in EXTERNALS.items():
                            match=rx.match(tail)
                            if match:
                                kind="named_external";label=name;end+=match.end();break
                        else:
                            if match:=CONSTITUTION.match(tail):
                                kind="constitutional_explicit" if constitutional_candidate(tail[match.end():]) else "qualified_unresolved"
                                end+=match.end()
                            elif EXTERNAL.match(tail):
                                kind="external_unresolved"
                last,endcol=b.position(end-1)
                if last-line>3:continue
                rows.append(dict(source=source,sha256=fp,coordinate_type=coordinate_type,
                    page=b.page,first_line=line,column=col,last_line=last,end_column=endcol,
                    origin_candidate=b.nearest_label,context=b.context,kind=kind,number=number,
                    suffix=suffix,instrument_candidate=label,span_sha256=sha256(text[m.start():end].encode()).hexdigest(),
                    reviewed=False,legal_status="unresolved"))
    return sorted(rows,key=lambda x:(x["page"],x["first_line"],x["column"],x["kind"]))

def generate():
    rows=[]
    for s in json.loads(MANIFEST.read_text(encoding="utf-8")):
        if s["id"]=="ro449":continue
        acquire(s,False)
        geom=s["id"]=="cnc"
        name="cnc-geometric" if geom else s["id"]
        d=json.loads(Path(f"data/normalized/{name}.json").read_text(encoding="utf-8"))
        if d["sha256"]!=s["sha256"] or len(d["pages"])!=s["paginas"]:raise ValueError("Cache edition mismatch")
        rows.extend(scan(s["id"],s["sha256"],d["pages"],"geometric" if geom else "physical"))
    keys=[(r["source"],r["page"],r["first_line"],r["column"],r["kind"]) for r in rows]
    if len(keys)!=len(set(keys)):raise ValueError("Duplicate candidate")
    return dict(coverage_complete=False,rows=rows,
        by_kind=dict(Counter(r["kind"] for r in rows)),by_source=dict(Counter(r["source"] for r in rows)),
        by_context=dict(Counter(r["context"] for r in rows)))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--check",action="store_true");a=p.parse_args()
    result=generate()
    if a.check:
        if json.loads(OUT.read_text(encoding="utf-8"))!=result:raise SystemExit("Discovery snapshot mismatch")
    else:OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print({k:v for k,v in result.items() if k!="rows"})
    print("Named external:",[(r["source"],r["page"],r["first_line"],r["origin_candidate"],r["number"],r["instrument_candidate"]) for r in result["rows"] if r["kind"]=="named_external"])
