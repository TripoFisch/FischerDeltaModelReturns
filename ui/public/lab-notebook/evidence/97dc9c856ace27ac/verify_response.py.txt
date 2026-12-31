"""Validate unconditional support, all-clock identities and factor stability."""
from math import isclose

from decomposition import (ANCHORS,BASIS,CONTROL,DAYS,FLOOR,HERE,LABELS,NAMES,STATIONS,
                           conclusion,digest,grouped,positions,read,references,synthetic)
from grade_sections import rows
from verify_projection import match


def typed():
    for row in rows(HERE/"factors.csv"):
        for k,x in row.items():
            if k in ("start","station","position","anchor","basis","model","reason"):
                continue
            if not x:
                row[k] = None
            elif k in ("n","blocks"):
                row[k] = int(x)
            elif k in ("eligible","stable"):
                row[k] = x=="True"
            else:
                row[k] = float(x)
        yield row


def check():
    synthetic()
    record = read(HERE/"receipt.json")
    assert record["archive"]==digest(CONTROL/"receipt.json")
    archived = read(CONTROL/"receipt.json")
    for day in DAYS:
        for key in NAMES:
            assert record["forecasts"][day][key]==archived["locks"][day]["records"][key]["projection"]
    support = {(r["start"],r["station"]):r for r in rows(HERE/"support.csv")}
    assert len(support)==len(DAYS)*len(STATIONS)
    tests = list(typed())
    expected = set()
    for (d,s),item in support.items():
        n,a = int(item["n"]),int(item["week1"])
        valid = n>=1008 and 0<a<n
        assert valid==(item["eligible"]=="True")
        if valid:
            expected.update((d,s,p,h,b,m) for p in positions(s) for h in references(s) for b in BASIS for m in NAMES)
    assert len(expected)==len(tests)
    for record in tests:
        key = tuple(record[k] for k in ("start","station","position","anchor","basis","model"))
        expected.remove(key)
        assert key[3] in ANCHORS and key[3]!=key[1]
        assert record["n"]==int(support[key[:2]]["n"])
        if record["eligible"]:
            assert record["condition"]<=100.
            factors = [origin+"_"+label for origin in ("seen","sim") for label in ("flow","stage","river")]
            confident = all(record[k]>max(FLOOR,2.*record[k+"_uncertainty"]) for k in factors)
            assert confident==record["stable"]
            assert abs(record["phase_residual"])<1.e-8
            assert isclose(record["ratio"],record["sim_flow"]/record["seen_flow"],rel_tol=1.e-10)
            assert isclose(record["energy"],sum(record[k+"_projection"] for k in LABELS),
                           rel_tol=1.e-10,abs_tol=1.e-9)
    assert not expected
    table = list(grouped(tests))
    match(table,HERE/"pooled.csv")
    assert read(HERE/"decision.json")==conclusion(table)
    print("Verified station and timestamp supports, factor reconstruction and omitted starts.")


if __name__=="__main__":
    check()
