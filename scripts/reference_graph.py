"""Reviewed references from specific publications; no automatic legal effect."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from scripts.history_ledger import sources,load

OUT=Path("results/reference-graph-pilot.json")

def generate():
    discovery=load("results/reference-discovery.json")
    src=sources()
    def loc(source,pages,role):
        s=src[source]
        if not pages or any(not 1<=p<=s.get("paginas",s.get("pages")) for p in pages):
            raise ValueError("Bad evidence locator")
        return dict(source=source,sha256=s["sha256"],pages=pages,role=role)
    def candidates(kind,origin,number=None,label=None):
        rows=[r for r in discovery["rows"] if r["kind"]==kind and r["origin_candidate"]==origin
              and r["number"]==number and r["instrument_candidate"]==label]
        return [dict(source=r["source"],sha256=r["sha256"],page=r["page"],line=r["first_line"],
                     column=r["column"],coordinate_type=r["coordinate_type"],span_sha256=r["span_sha256"])
                for r in rows]
    def internal(uid):
        return dict(kind="constitutional",uid=uid,version_reviewed=False)
    def external(title,number,identified_instrument):
        return dict(kind="external",title=title,article=number,instrument_hint=identified_instrument,
                    version_reviewed=False)
    a="EC.CRE.2008."
    rows=[
        dict(id="REF-RO449-RT3-6",origin=a+"RT.ART.3.NUM.6",
             origin_publication="ro449",target=external("Ley Orgánica de Régimen Municipal",27,"RO159-2005-12-05"),
             relation="explicit_named_law",evidence=[loc("ro449",[77],"visual_reference")],
             candidates=candidates("named_external",a+"RT.ART.3",27,"municipal"),
             target_document_status="not_reviewed",
             later_repeal=dict(source=loc("ro303",[112,113],"visual_repeal_and_final_clause"),
                               publication="2010-10-19",declared_effect="on_publication",
                               legal_cessation=None,transitional_scope="unresolved")),
        dict(id="REF-RO449-RT12",origin=a+"RT.ART.12",
             origin_publication="ro449",target=external("Ley Orgánica del Control del Gasto Electoral y de la Propaganda Electoral",10,"RO41-2000-03-22"),
             relation="explicit_named_law",evidence=[loc("ro449",[79],"visual_reference")],
             candidates=candidates("named_external",a+"RT.ART.12",10,"electoral_spending"),
             target_document_status="not_reviewed",
             later_repeal=dict(source=loc("codigo_democracia_tce",[138],"visual_consolidated_repeal_and_final_clause"),
                               publication="2009-04-27",declared_effect="after_official_election_results",
                               legal_cessation=None,transitional_scope="electoral_laws_retained_until_process_completion")),
        dict(id="REF-RO490-RT20",origin=a+"RT.ART.20",
             origin_publication="ro490",target=internal(a+"ART.179"),
             relation="explicit_constitutional",evidence=[loc("ro490",[3],"visual_reference_and_replacement")],
             candidates=candidates("constitutional_explicit",a+"RT.ART.20",179),
             target_document_status="text_present_in_instrument",later_repeal=None),
        dict(id="REF-RO490-179-PAR2",origin=a+"ART.179.PAR.2",
             origin_publication="ro490",target=internal(a+"ART.179.PAR.1"),
             relation="relative_previous_paragraph",
             evidence=[loc("ro490",[3],"visual_adjacent_paragraphs")],
             candidates=candidates("relative_unresolved",a+"ART.179"),
             target_document_status="text_present_in_instrument",later_repeal=None),
    ]
    transition=load("results/electoral-transition-2009.json")
    destinations={d["edge"]:d for d in transition["destinations"]}
    if set(destinations)!={r["id"] for r in rows if r["target"]["kind"]=="external"}:
        raise ValueError("External destination review mismatch")
    for r in rows:
        if r["id"] in destinations:
            d=destinations[r["id"]]
            if d["article"]!=r["target"]["article"] or not d["article_present"]:
                raise ValueError("Destination review identity mismatch")
            r["target_document_status"]="article_present_in_textual_copy"
            r["target_evidence"]=d["evidence"]
            r["target"]["version_reviewed"]=d["exact_historical_version_reviewed"]
            r["later_repeal"]["target_version_reviewed"]=False
        if r["id"]=="REF-RO449-RT12":
            c=transition["commencement"]
            r["later_repeal"]["source"]=loc("ro578",[53,54],"original_repeal_and_final_clause")
            r["later_repeal"]["general_commencement_corroborated"]=c["general_start_corroborated"]
            r["later_repeal"]["general_commencement_evidence"]=c["evidence"]
            r["later_repeal"]["retained_scope_end"]=c["retained_scope_end"]
            r["later_repeal"]["official_retrospective"]=c["official_retrospective"]
    for r,expected in zip(rows,(3,3,2,2)):
        if len(r["candidates"])!=expected:
            raise ValueError("Expected corroborating candidate observations changed")
        r.update(reference_identity_reviewed=True,legal_applicability="unknown",
                 f01="unknown" if r["target"]["kind"]=="external" else "documentary_target_present",
                 f02="unknown",f03="unknown",certified_legal_error=False)
    # Instrument-level references are not article-level edges. Topical leads
    # are separate from expressly cited destinations.
    routes=load("results/reference-routes.json")
    instrument_edges=[]
    for n,page,relation in ((8,78,"registration_deadlines"),(15,79,"conditional_application")):
        origin=a+"RT.ART."+str(n)
        mentions=[r for r in routes["rows"] if r["kind"]=="instrument_mention"
                  and r["origin_candidate"]==origin and r["instrument_candidate"]=="RO117-2000-07-11"]
        if len(mentions)!=3 or any(r["targets"] or r["context"]!="unclassified" for r in mentions):
            raise ValueError("Instrument observation mismatch")
        instrument_edges.append(dict(id=f"REF-RO449-RT{n}-LOE",origin=origin,origin_publication="ro449",
            target=dict(kind="external_instrument",title="Ley Orgánica de Elecciones",
                        instrument_hint="RO117-2000-07-11",article=None,version_reviewed=False),
            relation=relation,evidence=[loc("ro449",[page],"visual_instrument_reference")],
            target_evidence=loc("loe2000_tce",[1],"textual_codification_copy"),
            candidates=[dict(source=r["source"],sha256=r["sha256"],page=r["page"],
                line=r["first_line"],column=r["column"],coordinate_type=r["coordinate_type"],
                span_sha256=r["span_sha256"]) for r in mentions],
            topical_leads=([dict(articles=[40,41,42],evidence=loc("loe2000_tce",[8,9],"topical_leads_not_explicit_targets"))]
                           if n==8 else []),
            condition=("transition_registration_process" if n==8 else "not_opposed_and_contributes_to_electoral_process"),
            reference_identity_reviewed=True,exact_target_article=None,legal_applicability="unknown",
            f01="unknown",f02="unknown",f03="unknown",certified_legal_error=False))
    return dict(coverage_complete=False,edges=rows,instrument_edges=instrument_edges,unresolved_candidates_retained=True,
                legal_status="unresolved",local_target_versions_reviewed=0)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--check",action="store_true");a=p.parse_args()
    r=generate()
    if a.check:
        if load(OUT)!=r:raise SystemExit("Graph snapshot mismatch")
    else:OUT.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("Reviewed documentary edges:",len(r["edges"]),"; external:",sum(e["target"]["kind"]=="external" for e in r["edges"]))
