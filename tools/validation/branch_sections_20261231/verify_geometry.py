"""Verify aggregate storage and topology. The source run checks every bed knot."""
from mesh_geometry import (ARMS,CHANNELS,CLOCK,HERE,QUERY,REFERENCE,SCHEMES,SURVEY,digest,
                           distribute,quadrature,read,table)
import numpy as np


def check():
    book = read(HERE/"checks.json")
    assert book["clock"]==digest(CLOCK/"receipt.json")
    assert all(digest(SURVEY/name)==value for name,value in book["mapping"].items())
    comparison = table(HERE/"sections.csv")
    positions = table(HERE/"positions.csv")
    hold = table(HERE/"withheld.csv")
    assert len(comparison)==len(CHANNELS)*len(QUERY)*len(SCHEMES)*8
    assert len(positions)==len(CHANNELS)*len(QUERY)*len(SCHEMES)*2*4
    assert len(hold)==len(CHANNELS)*len(SCHEMES)*2
    for s in CHANNELS:
        row = book["arms"][s]
        top = row["topology"]
        assert (top["up"],top["down"],top["adjacent"])==ARMS[s]
        assert top["legacy_vertical"]=="NAVD88"
        assert top["current_vertical"]==("NAVD88" if s=="SUT" else "unconfirmed")
        intervals = top["original_intervals"]
        multiple = top["target_intervals"]//intervals
        matrix = distribute(intervals,multiple)
        np.testing.assert_allclose(quadrature(len(matrix))@matrix,quadrature(2*intervals+1))
        for mode in ("main","validation"):
            dims = row[mode]
            assert dims["donor_residual"]<1.e-12
            assert 0.<dims["minimum"]<=1.<=dims["maximum"] and dims["factor"]>0.
        for h in QUERY:
            active = {r["variant"]:r for r in comparison if r["site"]==s and float(r["stage"])==h
                      and r["survey"]=="primary"}
            assert set(active)==set(SCHEMES)
            for k,r in active.items():
                assert min(float(r[a]) for a in ("area","width","drag","perimeter"))>0.
                for key in ("area","width","perimeter"):
                    np.testing.assert_allclose(float(r[key]),float(active["original"][key]),rtol=1.e-10)
                if k!="equivalent":
                    assert float(r["roughness"])==top["roughness"]
            if h==REFERENCE:
                factor = row["main"]["factor"]
                for k,old in (("distributed","grid"),("equivalent","original")):
                    ratio = float(active[k]["drag"])/float(active[old]["drag"])
                    np.testing.assert_allclose(ratio,factor)
        for r in hold:
            assert int(r["n"])=={"SSS":12,"SUT":3}[r["site"]]
        for r in positions:
            flag = not r["margin"] or float(r["margin"])<=10.
            assert flag==(r["uncertain"]=="True")
    print("Rechecked material transfer, conservation, withheld support and location uncertainty.")


if __name__=="__main__":
    check()
