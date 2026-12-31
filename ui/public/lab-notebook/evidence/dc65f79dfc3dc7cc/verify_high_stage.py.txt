"""Check that all high-water masks and unchanged controls reproduce the earlier set."""
from pathlib import Path
from math import isclose
import json
import csv

HERE = Path(__file__).resolve().parent


def records(folder):
    with (folder/"high.csv").open() as f:
        return {(r["day"],r["site"],r["method"]):(int(r["n"]),float(r["sse"]))
                for r in csv.DictReader(f)}


def check(folder):
    control = records(HERE.parent/"prospect_device_network_20261231")
    current = records(folder)
    proof = json.loads((folder/"receipt.json").read_bytes())
    accepted = set(proof["allowed"])|{"base","dsm","mapped"}
    assert len(current)==len(accepted)*2*len(proof["details"])
    for (day,site,m),(n,sse) in current.items():
        assert n==control[day,site,"base"][0] and sse>=0. and m in accepted
        if not n:
            assert sse==0.
        if m in ("base","dsm","mapped"):
            assert isclose(sse,control[day,site,m][1],rel_tol=1.e-11)
    for site,expected in (("SUT",345),("MIR",340)):
        for m in accepted:
            assert sum(v[0] for (d,s,key),v in current.items() if s==site and key==m and
                       d.startswith(("10-","11-")))==expected


if __name__=="__main__":
    for variant in ("distributed","equivalent","mesh"):
        check(HERE/variant)
    print("High-water controls and all monitored supports matched.")
