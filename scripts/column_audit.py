"""CNC-only geometric extraction pilot; all parent assignments remain candidates."""
from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
import json
from pathlib import Path
import re

from pypdf import PdfReader

from corpus import CNC, MANIFEST, acquire, extract, write_json

FOOTER = ("Documento con posibles errores, digitalizado de la publicación original. "
          "Favor verificar con imagen. No imprima este documento a menos que sea absolutamente necesario.")
NUMERAL = re.compile(r"^([1-9][0-9]*)\.\s")
REPEAT = re.compile(r"^I\s+I\s*\.\s*", re.I)


@dataclass(frozen=True)
class Chunk:
    id: int
    x: float
    y: float
    text: str


@dataclass
class Line:
    chunks: list[Chunk]

    @property
    def x(self):
        return self.chunks[0].x

    @property
    def y(self):
        return self.chunks[0].y

    @property
    def text(self):
        return "".join(c.text for c in self.chunks).strip()


def group(chunks: list[Chunk]) -> list[Line]:
    rows: list[Line] = []
    for c in chunks:
        if rows and abs(c.y-rows[-1].y) <= 1.2 and abs(c.x-rows[-1].x) < 245:
            rows[-1].chunks.append(c)
        else:
            rows.append(Line([c]))
    return rows


def columns(chunks: list[Chunk]):
    foot = [c for c in chunks if c.y < 75]
    body = [c for c in chunks if c.y >= 75]
    if " ".join(" ".join(c.text for c in foot).split()) != FOOTER:
        raise ValueError("Unrecognized low-position text; refusing to discard")
    rows = group(body)
    counts = Counter(round(r.x) for r in rows)
    pairs = [(counts[a]+counts[b], a,b) for a in counts for b in counts if 235<=b-a<=260]
    if not pairs:
        raise ValueError("No column anchors")
    support, left, right = max(pairs)
    split = (left+right)/2+60
    cols = [sorted([r for r in rows if (r.x<split)==side],key=lambda r:-r.y)
            for side in (True,False)]
    if min(map(len,cols)) < 20:
        raise ValueError("Insufficient rows in a column")
    near = sum(abs(r.x-split)<25 for r in rows)
    collisions = sum(abs(a.y-b.y)<1.5 for col in cols for a,b in zip(col,col[1:]))
    # The chunks can move backwards in the PDF stream on fragmented glyphs.
    # Keep those fragments and report collisions, rather than guess missing letters.
    ordered = [(i+1,r) for i,col in enumerate(cols) for r in col]
    used = [c.id for _,r in ordered for c in r.chunks]+[c.id for c in foot]
    if sorted(used)!=sorted(c.id for c in chunks) or len(set(used))!=len(used):
        raise ValueError("Lost or duplicated chunk")
    profile = dict(chunks=len(chunks), body_chunks=len(body), footer_chunks=len(foot),
                   left_rows=len(cols[0]), right_rows=len(cols[1]),
                   anchor_left=left,anchor_right=right,anchor_support=support,
                   near_split=near,baseline_collisions=collisions,
                   geometric_ambiguity=bool(near or collisions))
    return ordered,profile


def collect(page):
    result = []
    def visit(t,cm,tm,fd,fs):
        if not t.strip():
            return
        if list(cm)!=[1,0,0,1,0,0] or len(t.strip().splitlines())!=1:
            raise ValueError("Unsupported text transform or multiline chunk")
        if not (0<=tm[4]<=595 and 0<=tm[5]<=842):
            raise ValueError("Unexpected text origin")
        result.append(Chunk(len(result),tm[4],tm[5],t))
    if page.rotation!=0 or list(page.mediabox)!=[0,0,595,842]:
        raise ValueError("Unsupported page geometry")
    page.extract_text(visitor_text=visit)
    return result


def generate():
    source = next(s for s in json.loads(MANIFEST.read_text(encoding="utf-8")) if s["id"]=="cnc")
    if source["sha256"]!=CNC:
        raise ValueError("Unrecognized CNC edition")
    reader = PdfReader(acquire(source,False))
    if len(reader.pages)!=source["paginas"]:
        raise ValueError("Unexpected page count")
    pages, raw_pages, positions, profiles = [],[],{},[]
    for i,page in enumerate(reader.pages,1):
        raw_pages.append(page.extract_text())
        if not 8<=i<=79:
            pages.append(raw_pages[-1])
            continue
        ordered,profile = columns(collect(page))
        profiles.append(dict(page=i,**profile))
        pages.append("\n".join(r.text for _,r in ordered))
        for j,(col,r) in enumerate(ordered,1):
            positions[i,j] = (col,r)
    old = extract(raw_pages,CNC)
    new = extract(pages,CNC)
    if [(e.uid,e.page) for e in old] != [(e.uid,e.page) for e in new]:
        raise ValueError("Article labels changed")
    old_repeat = json.loads(Path("results/text-repeat-review.json").read_text(encoding="utf-8"))
    old_rows = json.loads(Path("results/text-repeat-candidates.json").read_text(encoding="utf-8"))
    by_page = {p["page"]:p for p in profiles}
    labels = {(e.page,e.line):e.uid for e in new}
    current = None
    matches = []
    numeric = []
    for i,text in enumerate(pages,1):
        for j,line in enumerate(text.splitlines(),1):
            if (i,j) in labels:
                current=labels[i,j]
            elif line.strip() in ("DISPOSICIONES TRANSITORIAS","RÉGIMEN DE TRANSICIÓN","DISPOSICIÓN FINAL"):
                current=None
            if (i,j) not in positions or current is None:
                continue
            col,r=positions[i,j]
            loc=dict(page=i,geometric_line=j,column=col,y=round(r.y,2),
                     chunk_ids=[c.id for c in r.chunks],parent_candidate=current,
                     page_ambiguous=by_page[i]["geometric_ambiguity"])
            if m:=NUMERAL.match(line):
                numeric.append(dict(loc,number=int(m[1]),reviewed=False))
            if REPEAT.match(line):
                matches.append((loc,line))
    reviews=[]
    for old_review in old_repeat:
        p,lin=old_review["page"],old_review["line"]
        old_line=raw_pages[p-1].splitlines()[lin-1]
        prefix=" ".join(REPEAT.sub("",old_line.strip()).casefold().split()[:5])
        candidates=[loc for loc,line in matches if loc["page"]==p and
                    " ".join(REPEAT.sub("",line).casefold().split()[:5])==prefix]
        if len(candidates)!=1:
            raise ValueError(f"Repeat correspondence ambiguous at {p}:{lin}")
        loc=candidates[0]
        expected=old_review["actual_uid"].rsplit(".NUM.",1)[0]
        old_row=next(r for r in old_rows if r["page"]==p and r["first_line"]==lin)
        reviews.append(dict(old_page=p,old_line=lin,old_parent=old_row["nearest_label"],
                            expected_parent=expected,new_parent_matches=loc["parent_candidate"]==expected,
                            **loc))
    result=dict(source="cnc",sha256=CNC,profile_version=1,pages=profiles,
                label_count=len(new),same_label_page_sequence=True,
                numeral_candidates=len(numeric),
                numeral_candidates_ambiguous_pages=sum(r["page_ambiguous"] for r in numeric),
                numeral_candidates_unique_parent_number=len({(r["parent_candidate"],r["number"]) for r in numeric}),
                scope_verified=False)
    # Full reconstructed text stays local and is not a legal or canonical edition.
    local=dict(source="cnc",sha256=CNC,pages=pages,
               labels=[dict(uid=e.uid,page=e.page,geometric_line=e.line) for e in new],
               numeral_candidates=numeric)
    return result,reviews,local


def main(check):
    report,reviews,local=generate()
    for name,obj in (("column-profile",report),("column-review",reviews)):
        p=Path("results")/(name+".json")
        if check:
            if json.loads(p.read_text(encoding="utf-8"))!=obj:
                raise SystemExit("Snapshot mismatch: "+name)
        else:
            write_json(p,obj)
    write_json(Path("data/normalized/cnc-geometric.json"),local)
    print("PAGES",len(report["pages"]),"AMBIGUOUS",sum(p["geometric_ambiguity"] for p in report["pages"]))
    print("CHUNKS",sum(p["chunks"] for p in report["pages"]),"FOOTER",sum(p["footer_chunks"] for p in report["pages"]))
    print("NUMERAL_CANDIDATES",report["numeral_candidates"],"AMBIGUOUS_PAGES",report["numeral_candidates_ambiguous_pages"],"UNIQUE",report["numeral_candidates_unique_parent_number"])
    print("MATCHED_REVIEW",sum(r["new_parent_matches"] for r in reviews),"/",len(reviews))
    print(json.dumps(reviews,indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    main(parser.parse_args().check)
