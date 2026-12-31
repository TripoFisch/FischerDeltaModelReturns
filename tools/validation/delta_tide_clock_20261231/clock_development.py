"""Replay only intact 14-day earlier controls, separate from 2023 testing."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import numpy as np

from clock_files import OBSERVATION, PREDICTION, PRIOR, save, sf
from clock_math import levels
from clock_score import compare, summarize
from lock_tides import inputs
from tide_files import series
from tide_transfer import BUFFER, HORIZON, WEEK
from hindcast_data import panel


def evaluate(base,old,folder,store):
    sf.environment()
    rows, hashes, exclusions = [], {}, {}
    for blind in (False,True):
        region="blind" if blind else "development"
        previous=old/region/(region+"-lock.json")
        hashes[region]=sf.digest(previous)
        lock=sf.read(previous)
        for site,station in PRIOR.items():
            if not blind:
                observed=panel(store,folder/"noaa",site)[0][0]
            for key,t,group,y,a,_ in inputs(old,site,blind,folder,store):
                token=key+"-"+station
                row=lock["records"][token]
                if "sha256" not in row or len(a)!=WEEK+1+HORIZON+2*BUFFER:
                    exclusions[token]=row.get("reason","partial challenge")
                    continue
                path=old/region/(token+".npz")
                sf.require(sf.digest(path)==row["sha256"],"old digest")
                models,fits=levels(y,a,site)
                with np.load(path,allow_pickle=False) as src:
                    np.testing.assert_allclose(src["tide"],models["tide"],atol=1.e-12,rtol=0)
                if OBSERVATION[site]==PREDICTION[site]:
                    sf.require(np.array_equal(models["distinct"],models["tide"]),"same-site change")
                if blind:
                    observed,_,_=series(old,key,site,True,lock["sealed"])
                period="year2024" if blind else group
                values=compare(site,t,observed,models)
                if not values:
                    exclusions[token]="unverified target hours"
                for tag,data in values.items():
                    rows.append(dict(key=token,group=period,site=site,method=tag,
                                     lag=fits[tag]["shift_min"],**data))
    summary={g:{site:summarize([r for r in rows if r["group"]==g],site) for site in PRIOR}
             for g in ("year2024","early","challenge")}
    file=base/"development.csv"
    with file.open("x",newline="") as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    save(base/"prior.json",dict(summary=summary,omitted=exclusions,earlier=hashes,paired=sf.digest(file)))
    print("reproduced and compared",len(rows)//4,"excluded",len(exclusions))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for label in ("base","old","folder","store"):
        p.add_argument(label,type=Path)
    evaluate(**vars(p.parse_args()))
