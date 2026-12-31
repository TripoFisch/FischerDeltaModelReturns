"""Keep failed cases, numerical agreement and held-back physics decisions separate."""
from itertools import combinations
from pathlib import Path
from unittest.mock import patch
import json
import sys

import numpy as np

from common_grade import obs
from common_water import ATTRIBUTION,STATIONS
from control import DAYS,digest
from device_run import CONTROLS,METHODS,read
from gate_check import write
from pressure_terms import resolve
import grade_precision


def controls(raw,prior,build):
    jobs = {}
    for day in DAYS:
        for m,source in CONTROLS.items():
            current = read(raw/(day+"-"+m+".json"))
            reference = read(prior/(day+"-"+source+".json"))
            binary = "diagnostic" if m=="active_matched" else "baseline"
            assert current["binary"]==read(build/(binary+".json"))["binary"]
            assert current["day"]==day and current["mode"]==m and current["solver"]
            assert current["balances"]==reference["balances"]
            assert current["reproduced"]==current["projection"]==reference["projection"]
            assert digest(raw/(day+"-"+m+".npz"))==current["projection"]
            if source=="crest":
                assert current["internal"]==digest(raw/(day+"-"+m+"-water.npz"))
                assert reference["overflow"]==current["overflow"]
            jobs[day,m] = current
    return jobs


def freeze(raw,prior,build,spur,out):
    jobs = controls(raw,prior,build)
    accepted = []
    withheld = {}
    for m in METHODS:
        bad = []
        for day in DAYS:
            values = read(raw/(day+"-"+m+".json"))
            assert values["day"]==day and values["mode"]==m
            assert values["binary"]==read(build/"diagnostic.json")["binary"]
            if values["solver"]:
                assert values["projection"]==digest(raw/(day+"-"+m+".npz"))
                assert values["internal"]==digest(raw/(day+"-"+m+"-water.npz"))
            if not values["solver"] or not values["balances"]:
                bad.append(day)
            jobs[day,m] = values
        if bad:
            withheld[m] = bad
        else:
            accepted.append(m)
    out.mkdir(mode=0o700)
    book = {}
    for d in DAYS:
        prior = spur/(d+".npz")
        assert digest(prior)==read(spur/"receipt.json")[d]["predictions"]
        with np.load(prior,allow_pickle=False) as f:
            field = {k:f[k] for k in ("t",*ATTRIBUTION,"plain","mapped")}
        for method in accepted:
            with np.load(raw/(d+"-"+method+".npz"),allow_pickle=False) as f:
                np.testing.assert_array_equal(field["t"],f["t"])
                field[method] = f["values"]
        target = out/(d+".npz")
        with target.open("xb") as f:
            np.savez(f,**field)
        book[d] = dict(details={k:jobs[d,k] for k in (*CONTROLS,*METHODS)},predictions=digest(target))
    (out/"receipt.json").write_text(json.dumps(book,indent=2,allow_nan=False)+"\n")
    return accepted,withheld,book


def deviations(raw,out,active):
    for a,b in combinations(active,2):
        for d in DAYS:
            row = dict(first=a,second=b,day=d)
            with np.load(out/(d+".npz"),allow_pickle=False) as p:
                error = np.max(abs(p[a]-p[b]),axis=(0,1))
                row.update(station_rate_m3s=float(error[0]),station_level_m=float(error[1]))
            with np.load(raw/(d+"-"+a+"-water.npz"),allow_pickle=False) as x, np.load(
                    raw/(d+"-"+b+"-water.npz"),allow_pickle=False) as y:
                np.testing.assert_array_equal(x["t"],y["t"])
                for v in ("river","wetland","q"):
                    row[v] = float(abs(x[v]-y[v]).max())
            yield row


def tide(private,lab,out,active):
    for day in DAYS:
        with np.load(out/(day+".npz"),allow_pickle=False) as data:
            clock = data["t"]
            truth,_ = obs(day,clock,private,lab)
            for site in ("SUT","MIR","RYF","SGG","SSS"):
                j = list(STATIONS).index(site)
                for k,field in enumerate(("discharge","stage")):
                    target = truth[site][:,k]
                    ok = np.isfinite(target)
                    if ok.sum()<1008 or min(ok[:672].sum(),ok[672:].sum())<1:
                        continue
                    for m in ("base","dsm","plain","mapped",*active):
                        series = data[m][:,j,k]
                        detail = resolve(clock[ok],target[ok],series[ok],bool(k))
                        yield dict(day=day,site=site,field=field,method=m,**detail)


def main(private,lab,build,raw,precision,spur,out):
    active,withheld,book = freeze(raw,precision,build,spur,out)
    verdict = {}
    if active:
        groups = {k:"mapped" for k in active}
        with patch.object(grade_precision,"NULL",groups):
            verdict = grade_precision.qualify({k:v["details"] for k,v in book.items()},
                                               active,active,private,lab,out)
        rows = list(tide(private,lab,out,active))
        write(out/"timing.csv",rows)
        deltas = list(deviations(raw,out,active))
        if deltas:
            write(out/"numerical.csv",deltas)
    (out/"decision.json").write_text(json.dumps(dict(scored=verdict,withheld=withheld),
                                                 indent=2,allow_nan=False)+"\n")
    print("Numerically eligible",active,"withheld",withheld)


if __name__=="__main__":
    main(*(Path(v) for v in sys.argv[1:]))
