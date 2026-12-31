"""Issue once before the first 06 UTC test. Subsequent runs only verify saved products."""
import argparse
import json
from pathlib import Path
import time

import numpy as np

from fdmr_runner.native import Cycle
from measurements import check, digest, save
from pump_archive import BANDS, CLOCK, SITES, START, END, inspect_snapshot, read
from pumps import forecast, manifest

HERE = Path(__file__).resolve().parent


def sources():
    root = HERE.parents[2]
    scripts = ("measurements.py","compare_pumps.py","pumps.py","pump_archive.py",
               "issue.py","verify.py","checks.py")
    dependencies = ["python/fdmr_runner/"+s+".py" for s in ("version_canals","canals")]
    dependencies += ["python/fdmr_plugins/canal/__init__.py",
                     "tools/validation/watershed_support_20261231/canal_replay.py",
                     "tools/validation/watershed_support_20261231/support.py",
                     "regions/sf-bay-delta/canals.json","regions/sf-bay-delta/canals.toml"]
    return {str(f.relative_to(root)):digest(f.read_bytes()) for f in
            [*(HERE/s for s in scripts), *(root/q for q in dependencies)]}


def forecast_rows(sites,initial):
    for site in SITES:
        prior = {}
        for field in BANDS:
            eligible = [t for t in initial[site][field] if 0<START-t<=12*3600]
            if eligible:
                t = max(eligible)
                prior[field] = dict(observed=t,value=initial[site][field][t])
        sites[site]["persistence"] = prior
        for point in sites[site]["points"]:
            for field,branches in point["predictions"].items():
                for name,values in branches.items():
                    check(values.shape==CLOCK.shape and not np.isinf(values).any(),"bad prediction")
                    branches[name] = [float(x) if np.isfinite(x) else None for x in values]
                if field in prior:
                    branches["persistence"] = [prior[field]["value"]]*len(CLOCK)
    return sites


def build(region,cycle,initial,folder):
    baseline,ours = Cycle(cycle),Cycle(cycle/"versions/ours")
    info,samples,_ = inspect_snapshot(initial)
    check(info["prior"],"late persistence")
    sites,proof = forecast(region,baseline,ours,folder.parent,CLOCK)
    payload = dict(start=START,hours=CLOCK.tolist(),end=END,sites=forecast_rows(sites,samples))
    key = digest(json.dumps(payload,sort_keys=True,allow_nan=False).encode())
    high = dict()
    for site,record in sites.items():
        high[site] = dict(lon=record["lon"],lat=record["lat"],source=record["source"],
                          project=record["export"],persistence_times={k:v["observed"]
                                 for k,v in record["persistence"].items()},
                          cells=[dict(segment=p["segment"],distance_m=p["entry_offset_m"],
                                  lag_h=p["canal_travel_h"],
                                  counts={k:{arm:sum(v is not None for v in values)
                                                for arm,values in arms.items()}
                                          for k,arms in p["predictions"].items()})
                                 for p in record["points"]])
    descriptor = dict(sites=high,prior=digest((initial/"capture.json").read_bytes()),
                      initial=info["saved_at"], code=sources(), routes=proof,
                      archive=[manifest(v) for v in (baseline,ours)], values_sha256=key)
    return payload,descriptor


def issue(region,cycle,initial,folder, *, verify=False):
    payload,descriptor = build(region,cycle,initial,folder)
    file = folder/"predictions.json"
    receipt = HERE/"pump-lock.json"
    if verify:
        archived = read(receipt)
        check(read(file)==payload and digest(file.read_bytes())==archived.pop("forecast_sha256"),
              "changed trial")
        check(archived.pop("locked_at")<START and archived==descriptor,"changed dependencies")
    else:
        folder.mkdir(mode=0o700,exist_ok=False)
        save(file,payload)
        locked_at = int(np.ceil(time.time()))
        check(descriptor["initial"]<=locked_at<START, "missed issue")
        save(receipt,dict(**descriptor,locked_at=locked_at,forecast_sha256=digest(file.read_bytes())))
    print(read(receipt)["locked_at"], digest(receipt.read_bytes()), digest(file.read_bytes()))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("region","archive","initial","trial"):
        p.add_argument(k,type=Path)
    p.add_argument("--verify",action="store_true")
    a=p.parse_args()
    issue(a.region,a.archive,a.initial,a.trial,verify=a.verify)
