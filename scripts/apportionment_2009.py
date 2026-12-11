"""RT7 conditional arithmetic audit, no asserted legal conflict or historical canton."""
from fractions import Fraction
from itertools import product
from pathlib import Path
import argparse,json

OUT=Path("results/apportionment-2009.json")
TOTALS=(5,7,9,11,13,15)
POLICIES=((False,False),(False,True),(True,False),(True,True))

def nearest(p,x,up):
    if type(p) is not int or type(x) is not int or p<=0 or x<0 or type(up) is not bool:
        raise ValueError("Invalid quota")
    return (2*x+p-(not up))//(2*p)

def independent(n,u,r,urban_up,rural_up):
    if any(type(i) is not int for i in (n,u,r)) or n not in TOTALS or u<=0 or r<=0:
        raise ValueError("Require allowed total and two positive populations")
    p=u+r
    return max(1,nearest(p,n*u,urban_up)),max(1,nearest(p,n*r,rural_up))

def rational_oracle(n,u,r,urban_up,rural_up):
    # Separate Fraction implementation; no floating point.
    def round_q(q,up):
        lower=q.numerator//q.denominator
        rem=q-lower
        return max(1,lower+int(rem>Fraction(1,2) or (rem==Fraction(1,2) and up)))
    return round_q(Fraction(n*u,u+r),urban_up),round_q(Fraction(n*r,u+r),rural_up)

def generate():
    rows={str(n):{"scenarios":0,"excess":0,"exact":0,"shortfall":0,"strict_small":0} for n in TOTALS}
    for n,p in product(TOTALS,range(2,101)):
        for r in range(1,p):
            u=p-r
            for b,c in POLICIES:
                a=independent(n,u,r,b,c)
                if a!=rational_oracle(n,u,r,b,c):raise AssertionError("Oracle disagreement")
                d=rows[str(n)]
                d["scenarios"]+=1
                d["excess" if sum(a)>n else "shortfall" if sum(a)<n else "exact"]+=1
                if 2*n*r<p:
                    d["strict_small"]+=1
                    if a!=(n,1):raise AssertionError("Strict small quota violated")
    return {
        "source":"RO449 2008-10-20, Régimen de Transición art. 7; art. 3.6; LORM art. 27 (textual copy)",
        "source_page_pdf":78,
        "corroboration":[
            {"url":"https://apps.tce.gob.ec/jml/bajar/secretaria/EXPEDIENTES/085-09-001.pdf#page=24","page_pdf":24,"type":"CNE codification art. 7, visually reviewed, web only"},
            {"url":"https://www.cne.gob.ec/documents/Estadisticas/Atlas/capitulo%201%20web.pdf#page=6","page_pdf":6,"type":"CNE Atlas, retrospective, visually reviewed, web only"}
        ],
        "interpretation":"Independent nearest rounding and minimum one per positive constituency; all tie choices tested; no balancing rule presumed",
        "population_bound":100,"totals":list(TOTALS),"tie_policies":4,
        "witnesses":[{"n":5,"urban":99,"rural":1,"allocation_all_policies":[list(independent(5,99,1,b,c)) for b,c in POLICIES]},
                     {"n":5,"urban":50,"rural":50,"allocation_all_policies":[list(independent(5,50,50,b,c)) for b,c in POLICIES]}],
        "by_total":rows,
        "scenarios":sum(d["scenarios"] for d in rows.values()),
        "legal_status":"unresolved","actual_cantons_validated":0,
        "limits":["No verified historical canton population/seat distribution","No exhaustive search of corrective rules","Single-constituency case excluded","Synthetic ratio grid is not incidence or probability","No certified legal error"]
    }

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--check",action="store_true");a=parser.parse_args()
    result=generate()
    if a.check:
        if json.loads(OUT.read_text(encoding="utf-8"))!=result:raise SystemExit("Snapshot mismatch")
    else: OUT.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")
    print("Conditional scenarios:",result["scenarios"],"; actual cantons:",result["actual_cantons_validated"])
    print(result["by_total"])

if __name__=="__main__":main()
