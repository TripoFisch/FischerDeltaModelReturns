"""Independent budget and comparison checks for the coupled tract stress tests."""
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch
from math import isclose

import verify_island
from verify_high_stage import check
from verify_marsh import matched
from grade_tract import (cases,controls,read,conclusion,budget,allocation,relative,SCORES,
                         SECTIONS,INHERITED,METHODS,OPTIONS,rows,summarize,comparisons)
from tract_run import partition,G


HERE = Path(__file__).resolve().parent


def verify():
    geometry = read(HERE/"sections.json")
    assert {k:list(t) for k,t in partition().items()}==geometry["area"]
    for link in geometry["links"].values():
        assert link["length_m"]==link["to_mouth_m"]+link["inside_m"]
        radius = link["area_m2"]/link["perimeter_m"]
        scale = 1.+2.*G*link["length_m"]*link["roughness"]**2/radius**(4./3.)
        assert isclose(link["area_m2"]**2,scale*link["coefficient"]**2)
    count = 0
    for route,variant,key in cases():
        local = HERE/key
        prior = read(SECTIONS/variant/"receipt.json")["details"]
        with (patch.object(verify_island,"OPTIONS",OPTIONS),patch.object(verify_island,"HERE",local),
              redirect_stdout(StringIO())):
            verify_island.validate()
        check(local)
        for d,group in read(local/"receipt.json")["details"].items():
            assert all(group[c]==prior[d][c] for c in INHERITED)
            for m in METHODS:
                item = group[m]
                count += 1
                if item["solver"]:
                    budget(item,geometry,route)
                else:
                    assert item["failure"] and m not in read(local/"decision.json")
        transfer = [r for m in METHODS for r in allocation(local,m)]
        if transfer:
            matched(transfer,local/"shares.csv")
        matched(summarize(list(comparisons(rows(local/"pooled.csv")))),local/"network.csv")
        for origin,tag in ((controls(route,variant,HERE),"route"),(SECTIONS/variant,"third")):
            for name,op in SCORES.items():
                expected = relative(origin,local,op)
                if expected:
                    matched(expected,local/(tag+"_"+name+".csv"))
    assert count==96 and conclusion(HERE)==read(HERE/"decision.json")
    print("Matched 96 attempts, conserved area, opening coefficients, wave timing, errors and decisions.")


if __name__=="__main__":
    verify()
