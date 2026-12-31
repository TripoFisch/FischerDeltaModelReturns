"""Check class masks, temporal support and every published median with the standard library."""
from datetime import datetime
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics

from masks import interval

HERE = Path(__file__).resolve().parent


def records(key):
    with (HERE/(key+".csv")).open() as f:
        return list(csv.DictReader(f))


def verify():
    assert hashlib.sha256((HERE/"masks.py").read_bytes()).hexdigest()==(
        "4eb5ceba3de0c7c66ccead630193cc3d5a36690c741bda1b09d0a5a77a2e9990")
    source = json.loads((HERE/"receipts.json").read_bytes())
    ticks = set()
    for key,r in source.items():
        first,end = interval(r["day"])
        assert first<datetime.fromisoformat(r["time"])<end
        assert r["id"]==key and r["time"] not in ticks
        ticks.add(r["time"])
        for layer,details in r["assets"].items():
            assert layer in ("scl","nir","green") and len(details["hash"])==64
            assert details["tiles"] and key in details["url"]
            for k,t in details["tiles"].items():
                assert t["length"]>0 and t["offset"]>0 and len(t["sha256"])==64
    controls = {}
    for field,total,metrics in (("areas","coverage",("fraction","low","high","hectares")),
                                ("paths","continuity",("adjacent","diagonal"))):
        rows = records(field)
        assert len(rows)==len(ticks)*15*4
        keys = {}
        for r in rows:
            n,c,w = [int(r[k]) for k in ("total","valid","water")]
            assert n>0 and 0<=w<=c<=n
            assert (r["covered"]=="True")==(c>=.8*n)
            if c:
                assert math.isclose(w/c,float(r["fraction"]))
            else:
                assert not r["fraction"]
            assert math.isclose(w/n,float(r["low"]))
            assert math.isclose((n-c+w)/n,float(r["high"]))
            assert math.isclose(w*int(r["step"])**2/1.e4,float(r["hectares"]))
            assert r["time"] in ticks
            key = r["time"],r["method"],r["translation"]
            assert (*key,r["site"]) not in keys
            keys[*key,r["site"]] = r
        for (stamp,method,translation,site),r in keys.items():
            key = stamp,method,translation
            if field=="areas":
                wet = keys[*key,"river"]
                dry = keys[*key,"field"]
                controls[key] = wet["covered"]==dry["covered"]=="True" and (
                    float(wet["fraction"])>=.8 and float(dry["fraction"])<=.2)
            assert (r["controls"]=="True")==controls[key]
            eligible = controls[key] and r["covered"]=="True"
            if field=="paths":
                eligible = eligible and min(int(r["a"]),int(r["b"]))>0
                assert bool(r["adjacent"])==bool(r["diagonal"])==eligible
                assert r["adjacent"]!="True" or r["diagonal"]=="True"
            assert (r["use"]=="True")==eligible
        summary = records(total)
        assert len(summary)==3*3*5*4
        for r in summary:
            case = [x for x in rows if all(r[k]==x[k] for k in ("period","method","translation","site"))]
            valid = [x for x in case if x["use"]=="True"]
            assert int(r["passes"])==len(case) and int(r["usable"])==len(valid)
            assert (r["eligible"]=="True")==(len(valid)>=2)
            for k in metrics:
                if valid:
                    value = statistics.median((x[k]=="True" if field=="paths" else float(x[k])) for x in valid)
                    assert math.isclose(float(r[k]),value,abs_tol=1.e-12)
                else:
                    assert not r[k]
    print(len(ticks),"passes checked. All mask summaries and coverage controls reproduced.")


if __name__=="__main__":
    verify()
