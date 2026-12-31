"""Independent terminal, unit, clock and score consistency checks."""
import numpy as np
from grade_free import (DAYS,HERE,MODELS,STEPS,decision,extension,fields,pooled,read)
from grade_sections import rows
from verify_projection import match


def typed():
    for row in rows(HERE/"starts.csv"):
        for key,v in row.items():
            if key in ("day","method","week","scope","band","quantity"):
                continue
            if key=="supported":
                assert v in ("True","False")
                row[key] = v=="True"
            elif key in ("n","opposed"):
                row[key] = int(v)
            else:
                row[key] = float(v)
        yield row


def synthetic():
    x = np.arange(300.)
    runs = extension(x,900)
    np.testing.assert_array_equal(runs["repeat"],np.tile(x,3))
    assert (runs["hold"]==299.).all() and (runs["average"]==149.5).all()
    good = np.ones_like(x,bool)
    good[140] = False
    y,m,a = fields(x,good)
    assert len(y)==299 and len(m)==101
    assert np.all(a==49.5)
    assert set(STEPS)==set(-i for i in STEPS)


def main():
    synthetic()
    proof = read(HERE/"receipt.json")
    for d in DAYS:
        r = proof["inputs"][d]
        assert r["source"]["missing"]==0 and r["source"]["unit"].upper()=="CFS"
        assert not r["identity"]["as_issued"]
        assert r["graph"]["segments"]["410"]["start"]==330
        assert r["graph"]["segments"]["414"]["end"]==335
        for m in MODELS[:2]:
            match_cut = proof["checks"][d][m]
            original = r["closure"][m]
            assert match_cut["full"]==all(v["passed"] for v in original.values())
            assert match_cut["reduced"] and match_cut["wide_absolute"]
            assert match_cut["terminal_absolute_m3"]==original["node703"]["absolute_m3"]<=.001
            assert all(v["passed"] for k,v in original.items() if k!="node703")
    result = list(typed())
    match(list(pooled(result)),HERE/"pooled.csv")
    assert decision(result)==read(HERE/"decision.json")
    for row in rows(HERE/"terms.csv"):
        terms = ("supply","lateral","storage","closure")
        assert abs(sum(float(row[k+"_mean"]) for k in terms)-float(row["bias"]))<1.e-8
        assert abs(sum(float(row[k+"_share"]) for k in terms)-1.)<1.e-8
    for row in rows(HERE/"forcing.csv"):
        assert float(row["min"])<=float(row["mean"])+1.e-9<=float(row["max"])+2.e-9
    print("Cut, degenerate end, input units, paired clocks, projection and error identities verified.")


if __name__=="__main__":
    main()
