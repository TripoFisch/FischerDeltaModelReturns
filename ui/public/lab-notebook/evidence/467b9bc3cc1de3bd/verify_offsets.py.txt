"""Check archived results from sums of uncentered squares and replay every table."""

from collections import defaultdict
import csv
from dataclasses import replace
from math import fsum, sqrt
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def verify_numbers(study):
    """Do not use offsets.csv for this independent expansion of each squared error."""
    source = read(study["TRANSITION"]/"starts.csv")
    index = {(r["station"],r["location"],r["method"],r["start"],r["period"]): r
             for r in source if r["field"] == "stage"}
    early = study["EARLY"]
    prior = {}
    for s,p,m,d,t in index:
        first = [index.get((s,p,m,a,"all")) for a in early]
        if all(r and r["supported"] == "True" for r in first):
            prior[s,p,m] = (sum(int(r["n"])*float(r["raw_bias"]) for r in first) /
                            sum(int(r["n"]) for r in first))
    checked = 0
    for row in read(HERE/"errors.csv"):
        s,p,m,t = (row[k] for k in ("site","position","method","period"))
        dates = row["starts"].split()
        assert (row["prior_ok"] == "True") == ((s,p,m) in prior)
        total = defaultdict(list)
        n = 0
        for day in dates:
            current = index[s,p,m,day,t]
            assert current["supported"] == "True"
            count, raw = int(current["n"]), float(current["raw_bias"])
            n += count
            fitted = float(index[s,p,m,day,"all"]["raw_bias"])
            # Expand E[(e-c)^2] from the full-launch-centered moment, without
            # constructing the within-week spread. c may differ for every day.
            original = float(current["rmse"])**2
            offsets = dict(raw=0., launch=fitted, within=raw)
            if day in study["LATER"] and (s,p,m) in prior:
                offsets.update(prior_base=prior[s,p,"base"], prior_own=prior[s,p,m])
            if t == "week2":
                offsets.update(mid_base=float(index[s,p,"base",day,"week1"]["raw_bias"]),
                               mid_own=float(index[s,p,m,day,"week1"]["raw_bias"]))
            for rule,c in offsets.items():
                total[rule].append(count * (original+(fitted-c)*(2*raw-fitted-c)))
        assert n == int(row["n"])
        for rule in study["RULES"]:
            if rule not in total:
                assert row[rule] == ""
            else:
                assert len(total[rule]) == len(dates)
                expected = sqrt(fsum(total[rule])/n)
                study["near"](expected,float(row[rule]))
                checked += 1
    return checked


def verify_cutoffs(study):
    records = study["load"]()
    prior, mid = study["freeze"](records)
    assert {s for s,p,m in prior} == set("FPT GES MIR RYF SDC SSS SUT".split())
    # Poison later outcomes and the earlier week flags, which depend on full support.
    for_clock = {k: (v if k[0] in study["EARLY"] and k[-1] == "all" else
                     replace(v, mean=123., supported=False)) for k,v in records.items()}
    assert study["prior_offsets"](for_clock) == prior
    for eligible in study["EARLY"]:
        reduced = {k:v for k,v in records.items() if k[0] != eligible}
        assert not study["prior_offsets"](reduced)
    for key,value in mid.items():
        first = records[*key,"week1"]
        only = {(*key,"week1"): replace(first, supported=not first.supported, launch=123.)}
        assert study["midpoint_offsets"](only) == {key:value}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    study = run_path(str(HERE/"stage_offsets.py"))
    with TemporaryDirectory() as tmp:
        output = Path(tmp)/"offsets"
        study["main"](output)
        artifacts = {f.name for f in HERE.iterdir() if f.suffix in (".csv",".json")}
        assert {p.name for p in output.iterdir()} == artifacts
        for f in output.iterdir():
            assert f.read_bytes() == (HERE/f.name).read_bytes().replace(b"\r\n",b"\n")
    verify_cutoffs(study)
    print("Historical replay, date isolation and pooled RMS checks passed", verify_numbers(study))
