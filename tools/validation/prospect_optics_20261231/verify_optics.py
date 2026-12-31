"""Check all public contrasts and direction counts without any private readings."""
from pathlib import Path
import csv
import json
import math
import statistics

HERE = Path(__file__).resolve().parent
DAYS = ("08-19","09-03","10-03","10-18","11-02","11-19")
DATES = {"prior":DAYS[:2],"later":DAYS[2:], **{d:(d,) for d in DAYS}}


def rows(name):
    with (HERE/(name+".csv")).open() as f:
        return list(csv.DictReader(f))


def validate():
    data = json.loads((HERE/"sources.json").read_bytes())
    assert set(data["pages"])==set(DAYS) and len(data["screens"])==24
    assert len(set(r["sha256"] for r in data["pages"].values()))==6
    signs = rows("discharges")
    methods = set(data["methods"])|{"meter"}
    assert len(signs)==6*3*len(methods)
    source = {}
    for r in signs:
        key = r["day"],r["station"]
        assert key[0] in DAYS and key[1] in ("SUT","MIR","RYF")
        assert (*key,r["method"]) not in source
        source[*key,r["method"]] = r
    for (d,s,m),r in source.items():
        orig = source[d,s,"meter"]
        assert m in methods
        assert all(orig[k]==r[k] for k in ("n","strong","conflicts","covered","strong_flood"))
        if r["covered"]!="True":
            assert not r["flood_Mm3"] and not r["strong_missed"]
            continue
        n,strong,neg = [int(r[k]) for k in ("n","strong","strong_flood")]
        assert n>=1008 and n>=strong>=neg>=0 and int(r["conflicts"])==0
        assert 0<=int(r["flood_rows"])<=n and float(r["flood_Mm3"])>=0.
        assert 0<=int(r["strong_missed"])<=neg
        assert 0<=int(r["false_return"])<=strong-neg
        assert 0<=int(r["weak_prediction"])<=strong
        total = sum(int(r[k]) for k in ("strong_missed","false_return","weak_prediction"))
        assert total<=strong and (m!="meter" or total==0)
    blocks = rows("blocks")
    assert len(blocks)==sum(4*math.ceil((1344 if k!="11-19" else 1328)/100) for k in DAYS)
    keys = set()
    for b in blocks:
        key = b["day"],b["sensor"],b["comparison"],b["first_quarter"]
        assert key not in keys and int(key[-1])%100==1
        keys.add(key)
        good,flood,ebb = [int(b[k]) for k in ("good","flood","ebb")]
        assert flood+ebb<=good<=100
        valid = good>=90 and min(flood,ebb)>=12
        assert valid==(b["covered"]=="True")==bool(b["miner_flood_minus_ebb"])
        assert bool(b["ryer_flood_minus_ebb"])==(valid and b["comparison"]=="paired")
    pooled = rows("pooled")
    assert len(pooled)==32
    for line in pooled:
        valid = [b for b in blocks if b["covered"]=="True" and b["day"] in DATES[line["period"]]
                 and b["sensor"]==line["sensor"] and b["comparison"]==line["comparison"]]
        assert int(line["blocks"])==len(valid)
        for k in line:
            if k.endswith("_positive"):
                v = k[:-9]
                samples = [float(b[v]) for b in valid if b[v]]
                if samples:
                    assert int(line[k])==sum(x>0. for x in samples)
                    assert math.isclose(statistics.median(samples),float(line[v]),abs_tol=1.e-12)
                else:
                    assert not line[k] and not line[v]
    print(len(signs),"direction scores and",len(blocks),"chemical blocks verified.")


if __name__=="__main__":
    validate()
