"""Use the original crest mask and sensor support unchanged for mapped wetland tests."""
import csv
import json
from pathlib import Path

import numpy as np

from common_grade import obs
from common_water import STATIONS
from control import DAYS, opened
from gate_check import write
from island_grade import values
from overflow import CREST


def high_rows(raw,reference,spur,private,lab,methods):
    for day in DAYS:
        t,models,_ = values(day,raw,reference,spur,methods)
        ticks,grid,_,levels = opened(day)
        j = grid.channel_ids.index(389)
        assert grid.node_ids[grid.net.up[j]]==307
        idx = np.searchsorted(ticks,t)
        np.testing.assert_array_equal(ticks[idx],t)
        high = levels[j][idx,0]>CREST
        truth,_ = obs(day,t,private,lab)
        for site in ("MIR","SUT"):
            target = truth[site][:,0]
            sample = high&np.isfinite(target)
            for m,data in models.items():
                rate = data[:,list(STATIONS).index(site),0]
                error = rate[sample]-target[sample]
                yield dict(day=day,method=m,site=site,n=int(sample.sum()),sse=float(error@error))


def high_scores(raw,reference,spur,private,lab,out):
    allowed = json.loads((out/"receipt.json").read_bytes())["allowed"]
    rows = list(high_rows(raw,reference,spur,private,lab,allowed))
    archive = Path(__file__).resolve().parents[1]/"prospect_device_network_20261231"/"high.csv"
    with archive.open() as f:
        previous = {(r["day"],r["method"],r["site"]):r for r in csv.DictReader(f)}
    for row in rows:
        if row["method"] in ("base","dsm","mapped"):
            control = previous[row["day"],row["method"],row["site"]]
            assert row["n"]==int(control["n"])
            np.testing.assert_allclose(row["sse"],float(control["sse"]),rtol=1.e-11)
    write(out/"high.csv",rows)
