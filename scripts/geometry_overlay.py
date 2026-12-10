"""Apply only visually reviewed overlays to a separate local text projection.

Coordinates are in the immutable geometric input, not the projected text.
Never reuse the original index against the projected pages.
"""
import argparse
import json
from pathlib import Path

PATCH = Path("research/geometry-overlays.json")
OUT = Path("data/normalized/cnc-reviewed-overlay.json")


def apply(data: dict, patch: dict, sites: list[dict], manifests: list[dict]) -> dict:
    by_id = {r["id"]: r for r in manifests}
    if (data["sha256"] != patch["cnc"] or patch["cnc"] != by_id["cnc"]["sha256"]
            or patch["ro449"] != by_id["ro449"]["sha256"]):
        raise ValueError("Edition mismatch")
    by_site = {r["id"]: r for r in sites}
    ordered = sorted(patch["windows"], key=lambda w: (w["page"], w["first"]))
    pages = [s.splitlines() for s in data["pages"]]
    spans = {}
    seen = set()
    for w in ordered:
        p, first, last = w["page"], w["first"], w["last"]
        if type(p) is not int or not 1 <= p <= len(pages):
            raise ValueError("Invalid page")
        site = by_site[w["site"]]
        if (w["site"] in seen or site["page"] != p or site["ro449_pdf"] != w["ro449_page"]
                or site["column"] != w["column"] or not 1 <= first <= last <= len(pages[p-1])
                or not all(first <= i <= last for i in site["lines"])
                or w["legal_error"] is not False):
            raise ValueError("Invalid overlay locator")
        seen.add(w["site"])
        if p in spans and spans[p][-1]["last"] >= first:
            raise ValueError("Overlapping overlays")
        if pages[p-1][first-1:last] != w["before"]:
            raise ValueError("Original window mismatch")
        spans.setdefault(p, []).append(w)
    projected = []
    for p, lines in enumerate(pages, 1):
        output = []
        start = 0
        for w in spans.get(p, []):
            output.extend(lines[start:w["first"]-1])
            output.extend(w["after"])
            start = w["last"]
        output.extend(lines[start:])
        projected.append("\n".join(output))
    return {"source":"cnc","sha256":data["sha256"],"projection":"reviewed_windows_only",
            "coordinates":"original_geometry_only","scope_verified":False,
            "patch_sites":[w["site"] for w in ordered], "pages":projected}


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def generate():
    return apply(load("data/normalized/cnc-geometric.json"), load(PATCH),
                 load("results/geometry-sites.json"), load("data/manifests/cre.json"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    result = generate()
    if args.check:
        if load(OUT) != result:
            raise SystemExit("Overlay projection mismatch")
    else:
        OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("Reviewed overlay sites:", len(result["patch_sites"]))
