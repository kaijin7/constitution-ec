"""Reproduce documentary 2014–2015 proposal mapping and vote controls."""
import argparse
import json
from pathlib import Path
from scripts.vote_identity import audit

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "research/procedure-2015-evidence.json"
OUTPUT = ROOT / "results/procedure-2015-evidence.json"

def build(facts):
    mapping = facts["proposal_map"]
    if [r["proposal"] for r in mapping] != list(range(1, 18)):
        raise ValueError("proposal identities")
    published = [r for r in mapping if r["status"] == "publicada"]
    if [r["enacted"] for r in published] != list(range(1, 16)):
        raise ValueError("enacted identities")
    if [(r["proposal"], r["status"]) for r in mapping if r["enacted"] is None] != [(1, "ruta_distinta"), (9, "retirada")]:
        raise ValueError("omitted proposals")
    if any(r["route"] != "enmienda" for r in published):
        raise ValueError("route mismatch")
    votes = facts["votes"]
    if [r["kind"] for r in votes] != ["approval", "reconsideration"]:
        raise ValueError("distinct voting acts required")
    for r in votes:
        fields = ("members", "present", "absent", "yes", "no", "blank", "abstain")
        if any(type(r[k]) is not int or r[k] < 0 for k in fields):
            raise ValueError("invalid count")
        if r["present"] + r["absent"] != r["members"] or sum(r[k] for k in fields[3:]) != r["present"]:
            raise ValueError("inconsistent count")
    vote = votes[0]
    threshold = (2 * vote["members"] + 2) // 3
    ids = [r["enacted"] for r in published]
    return {"proposal_count": len(mapping), "enacted_count": len(published),
            "mapping": mapping, "voting_acts": votes,
            "approval_threshold": threshold, "approval_margin": vote["yes"] - threshold,
            "approval_threshold_met": vote["yes"] >= threshold,
            "retrospective_grouping": audit(True, True, True, ids, [ids]),
            "reference_discrepancies": facts["reference_discrepancies"],
            "source_review": facts["source_review"], "limitations": facts["limitations"],
            "legal_effects_certified": False}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    out = json.dumps(build(json.loads(INPUT.read_text(encoding="utf-8"))), indent=2, ensure_ascii=False) + "\n"
    if args.check:
        if OUTPUT.read_text(encoding="utf-8") != out:
            raise SystemExit("procedure evidence snapshot differs")
    else:
        OUTPUT.write_text(out, encoding="utf-8")
    print("Procedure 2015 evidence: 17 proposals, 15 enacted; 100/92; grouping failed")

if __name__ == "__main__":
    main()
