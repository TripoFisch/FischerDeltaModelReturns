"""Distinguish exact issued-array identity from floating point phase summaries."""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np

from clock_files import GAUGES, save, sf
from clock_math import same_reference


def audit(base):
    evidence=sf.read(base/"clock-screen.json")
    seal=base/"sealed/clock-lock.json"
    sf.require(evidence["lock"]==sf.digest(seal),"different issue")
    verified={}
    for record,meta in sf.read(seal)["records"].items():
        if not same_reference(meta["observed"],meta["prediction"]) or "sha256" not in meta:
            continue
        file=base/"sealed"/(record+".npz")
        sf.require(sf.digest(file)==meta["sha256"],"different arrays")
        with np.load(file,allow_pickle=False) as x:
            sf.require(np.array_equal(x["tide"],x["distinct"]),"forecast changed")
        verified[record]=meta["site"]
    phase={"timing","amplitude","abs_timing","abs_amplitude"}
    discrepancy={}
    for site in GAUGES:
        if site not in verified.values():
            continue
        row=evidence["sites"][site]
        a,b=row["tide"],row["distinct"]
        sf.require(all(a[k]==b[k] for k in a if k not in phase),"non-innovating station changed")
        discrepancy[site] = {k:abs(a[k]-b[k]) for k in phase}
        sf.require(max(discrepancy[site].values())<1.e-10,"phase result changed materially")
    gauges=evidence["gauges"].values()
    group={}
    for name in ("all","standard","daylight","transition"):
        rows=[r for r in gauges if r["status"]=="ok" and (name=="all" or r["weather_clock"]==name)]
        if not rows:
            continue
        lag=[r["later_at_amorco_min"] for r in rows]
        group[name]=dict(starts=len(rows),pairs=sum(r["pairs"] for r in rows),mean_min=float(np.mean(lag)),
                         minimum_min=min(lag),maximum_min=max(lag),minimum_r=min(r["delta30_r"] for r in rows))
    prior=evidence["gates"]["distinct"]
    sf.require(not prior["passed"] and not prior["transfer"],"revisit conclusion")
    save(base/"identity.json",dict(raw_equal=len(verified),records=verified,derived_differences=discrepancy,
         observed=group,old_gate=prior,screen=sf.digest(base/"clock-screen.json"),
         corrected=dict(prior,identical=bool(verified),passed=bool(verified) and prior["martinez"]
                        and prior["count"] and prior["transfer"])))
    print("identical arrays",len(verified),group)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("base",type=Path)
    audit(**vars(p.parse_args()))
