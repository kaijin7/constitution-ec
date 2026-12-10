"""Mandate compliance pilot; documentary finding is not judicial adjudication."""
from datetime import date
from itertools import product
import json
from pathlib import Path
from scripts.history_ledger import sources

OUT=Path("results/mandate-2018.json")

def timing(reviewed, due, adopted):
    if not reviewed or due is None or adopted is None:
        return "unknown"
    return "passed" if adopted<=due else "failed"

def grouping(applicable,reliable,complete,sizes):
    if not all(type(x) is bool for x in (applicable,reliable,complete)):
        raise ValueError("Flags must be boolean")
    if not all(type(n) is int and n>=0 for n in sizes):
        raise ValueError("Sizes must be natural numbers")
    if not applicable or not reliable:
        return "unknown"
    if any(n>1 for n in sizes):
        return "failed"
    return "passed" if complete and sizes and all(n==1 for n in sizes) else "unknown"

def generate():
    src=sources()
    loc=[]
    for id,pages,role in [
      ("sent018",[49,53,54],"judgment_text"),
      ("sent21_20_is",[2,3,6,7],"judicial_confirmation_of_mandate"),
      ("mdt21_20_is",[2],"party_reported_notification"),
      ("ro326",[51,52,101,102,103,104],"official_reform_web_text"),
      ("lofl2025",[1,52,53,54],"consolidation_text"),
      ("acta930",[88,89,90],"single_article_motion")]:
        m=src[id]
        assert all(1<=p<=m.get("paginas",m.get("pages")) for p in pages)
        loc.append(dict(id=id,pages=pages,role=role,sha256=m["sha256"]))
    due=date(2019,8,2)
    milestones={"signed_text":"2020-10-05","published":"2020-11-10",
                "general_commencement":"2021-05-14"}
    return dict(id="EC-CRE-MANDATE-OBS-0001",mandate="018-18-SIN-CC:4",
        interim_rule="018-18-SIN-CC:5",authority="Asamblea Nacional",
        notification_reported="2018-08-02",notification_reviewed=None,
        term_years=1,deadline_scenario=str(due),deadline_reviewed=None,
        reasoning_anchor="decision_date",operative_anchor="notification",
        commission_referral={"date":"2018-09-25","resolution":"CAL-2017-2019-490",
           "source":"https://archivo.asambleanacional.gob.ec/index.php/decisiones-de-la-sentencia-no-018-18-sin-cc-de-la-corte-constitucional",
           "evidence":"archive_catalogue_only"},
        response="RO326 art.62 -> LOFL art.73",instrument_found=True,
        individual_vote_required=True,section_or_block_prohibited=True,
        milestones=milestones,days_after_hypothetical_deadline={
            k:(date.fromisoformat(v)-due).days for k,v in milestones.items()},
        first_adequate_instrument_confirmed=False,coverage_complete=False,
        timing=timing(False,due,date.fromisoformat(milestones["signed_text"])),
        material_status="instrument_found",legal_status="UNRESOLVED",
        controls=[
         dict(id="2015-court-benchmark",sizes=[15],yes=100,no=8,abstention=1,registered=109,
              grouping=grouping(True,True,True,[15]),basis="retrospective court-described block; not retroactive LOFL"),
         dict(id="2024-art138-motion",sizes=[1],grouping=grouping(True,True,True,[1]),
              basis="recorded single constitutional article motion; does not certify entire procedure")],
        certified_legal_error=False,sources=loc,
        external_sources=[
         "https://www.asambleanacional.gob.ec/es/noticia/71881-con-nuevas-autoridades-asamblea-nacional-inicia-su",
         "https://www.asambleanacional.gob.ec/es/noticia/71330-asamblea-trabaja-en-transicion-ordenada-hacia-el-nuevo-periodo-legislativo",
         "https://www.asambleanacional.gob.ec/es/system/files/sro326_20201110.pdf#page=51"],
        missing=["original notification","complete chain of earlier regulations and scope",
                 "review of time computation and possible suspension","legal or judicial assessment of timeliness"])

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--check",action="store_true");a=p.parse_args()
    r=generate()
    if a.check:
        assert json.loads(OUT.read_text(encoding="utf-8"))==r
    else:
        OUT.write_text(json.dumps(r,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print(r["days_after_hypothetical_deadline"],r["material_status"],r["timing"])
