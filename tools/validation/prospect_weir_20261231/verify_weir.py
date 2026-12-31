"""Check saved threshold tests, without materializing hydraulic archives."""
import csv
from pathlib import Path


def rows(name):
    with Path(__file__).with_name(name+".csv").open() as s:
        return list(csv.DictReader(s))


def check():
    days = ("08-19","09-03","10-03","10-18","11-02","11-19")
    table = {(r["day"],r["node"],r["mode"]):r for r in rows("river")}
    assert len(table)==6*2*4
    for d in days:
        for node in ("307","308"):
            reports = [table[d,node,k] for k in ("lower","surface","upper","approach")]
            assert all(int(r["steps"])==(3984 if d=="11-19" else 4032) for r in reports)
            for metric in ("samples","hours","peak_index_m3s","total_index_m3"):
                low,normal,high,kinetic = (float(r[metric]) for r in reports)
                assert 0<=low<=normal<=high and normal<=kinetic
            for r in reports:
                assert float(r["hours"]) <= int(r["steps"])/12.
                assert int(r["samples"])<=int(r["steps"])
                if float(r["max_head_m"])<=0.:
                    assert float(r["total_index_m3"])==0.
    envelopes = rows("surfaces")
    assert len(envelopes)==12
    for r in envelopes:
        if r["complete"]=="True":
            acceptable = float(r["all_steps_including_warmup_max_m"])<=7*.3048
            assert (r["interval"]=="excluded")==acceptable
    print("Verified nominal, lower, upper and approach checks for all available starts.")


if __name__=="__main__":
    check()
