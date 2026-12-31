"""Independently verify the reported error decomposition and rolling balances."""
import csv
import json
import math
from pathlib import Path


HERE = Path(__file__).resolve().parent
BANDS = ("mean","twice_daily","daily","remainder")


def rows(name):
    with (HERE/(name+".csv")).open() as f:
        return list(csv.DictReader(f))


def check():
    methods = json.loads((HERE/"methods.json").read_bytes())
    allowed = set(methods["included"])
    support = {(r["day"],r["station"],r["field"]):int(r["n"]) for r in rows("support")
               if r["eligible"]=="True"}
    table = {}
    for r in rows("terms"):
        key = r["day"],r["station"],r["field"]
        assert support[key]==int(r["n"])>=1008
        assert r["method"] in allowed
        assert (*key,r["method"]) not in table
        table[*key,r["method"]] = r
        total = sum(float(r[k+"_sse"]) for k in BANDS)
        assert math.isclose(total,float(r["sse"]),abs_tol=1.e-9)
        assert math.isclose(total,int(r["n"])*float(r["rmse"])**2,abs_tol=1.e-9)
        if r["field"]!="discharge":
            assert float(r["mean_sse"])<1.e-12
    assert len(table)==len(support)*len(allowed)
    for r in rows("pooled"):
        selection = [table[d,r["station"],r["field"],r["method"]] for d in r["starts"].split()]
        n = sum(int(a["n"]) for a in selection)
        assert n==int(r["n"])
        combined = sum(float(v["sse"]) for v in selection)
        for size in BANDS:
            energy = sum(float(v[size+"_sse"]) for v in selection)
            assert math.isclose(n*float(r[size+"_rms"])**2,energy,abs_tol=1.e-9)
            if combined:
                assert math.isclose(energy/combined,float(r[size+"_fraction"]),abs_tol=1.e-10)
    windows = {}
    for r in rows("water"):
        key = r["day"],r["group"]
        n = int(r["n"])
        assert n==windows.setdefault(key,n) and 0<=int(r["opposed"])<=n
        if not n:
            continue
        for k in ("FPT","SUT","SSS","SDC","branches","remainder"):
            assert math.isclose(float(r["model_"+k])-float(r["measured_"+k]),
                                float(r["bias_"+k]),abs_tol=1.e-9)
        assert math.isclose(float(r["bias_FPT"])-float(r["bias_branches"])-float(r["bias_SDC"]),
                            float(r["bias_remainder"]),abs_tol=1.e-9)
    print("Checked",len(table),"paired decompositions and",len(windows),"supply groups.")


if __name__=="__main__":
    check()
