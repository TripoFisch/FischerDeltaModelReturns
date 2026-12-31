"""Check same-input margins and support from the published summaries alone."""
import csv
import json
from pathlib import Path
from math import isclose, sqrt


HERE = Path(__file__).resolve().parent
PERIODS = {"prior":["08-19","09-03"],"october":["10-03","10-18"],"november":["11-02","11-19"],
           "additional_later":["10-18","11-19"],"all_later":["10-03","10-18","11-02","11-19"],
           "original":["09-03","10-03","11-02"],"original_later":["10-03","11-02"]}


def rows(path):
    with (HERE/path).open() as f:
        return list(csv.DictReader(f))


def verify():
    archive = json.loads((HERE/"receipt.json").read_bytes())
    assert set(archive) == set(PERIODS["prior"]+PERIODS["all_later"])
    for d,record in archive.items():
        assert record["records"] == 6049 and record["channels"] == 553
        assert record["matched_probe"]["initial_level_m"] == 0.
        assert record["matched_probe"]["initial_source_m3s"] == 0.
        assert record["matched_probe"]["original_pools"] == 10
        assert record["historical_probe"]["original_pools"] == 9
        assert record["historical_probe"]["initial_level_m"] > 0.
        for quantity in ("max_reference_flow_m3s","max_reference_level_m"):
            assert (record[quantity]==0.) == (d=="11-19")
    timed = {(r["start"],r["station"],r["field"],r["method"]):r for r in rows("starts.csv")
             if r["period"]=="all" and r["supported"]=="True"}
    actual = {}
    for r in rows("pooled.csv"):
        period = r["period"]
        key = r["station"],r["field"],r["method"]
        days = [d for d in PERIODS[period] if (d,*key) in timed]
        assert sorted(days)==sorted(r["starts"].split())
        group = [timed[d,*key] for d in days]
        n = sum(int(v["n"]) for v in group)
        assert n==int(r["n"]) and n>=1008
        value = sqrt(sum(int(v["n"])*float(v["rmse"])**2 for v in group)/n)
        assert isclose(value,float(r["rmse"]),abs_tol=1.e-10)
        for k in ("strong","opposed"):
            if r[k]:
                assert int(r[k]) == sum(int(v[k]) for v in group)
        actual[period,*key] = n,value
    wins = {"stage":0,"discharge":0}
    for r in rows("margins.csv"):
        key = r["period"],r["station"],r["field"]
        n,score = actual[*key,r["method"]]
        for m in ("legacy","dsm","weighted"):
            count,other = actual[*key,m]
            assert n == count == int(r["n"])
            assert isclose(score-other,float(r[m]),abs_tol=1.e-10)
        if key[0]=="all_later" and r["method"]=="center":
            wins[r["field"]] += int(float(r["dsm"])<0.)
    assert wins=={"stage":10,"discharge":6}
    assert not any(x["passed"] for period in json.loads((HERE/"decision.json").read_bytes()).values()
                   for x in period.values())
    print("Six exact controls, matched summary rows and wetland decision verified.")


if __name__ == "__main__":
    verify()
