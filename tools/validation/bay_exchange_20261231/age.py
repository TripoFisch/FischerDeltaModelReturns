"""Paired impact on historical residence estimates at the fixed forecast cutoff."""
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import time

import numpy as np

from qdiag import REGION, exchange, load_inputs


def compare(root, issue):
    cfg = exchange.load(REGION)
    ac = cfg["age"]
    m,archive,grid,obs,_,_,support = load_inputs(root,issue)
    del archive
    m.as_sea(cfg.get("sea", ["open"]))
    ts, fields = m.fields()
    end = datetime.strptime(issue,"%Y%m%dT%H%MZ").replace(tzinfo=timezone.utc).timestamp()
    past = ts<=end
    assert ts[past][-1]==end
    mouth = cfg["mouth"]
    a,b = (m.lonlat_to_xy(*p) for p in mouth["line"])
    side = exchange.sides(m,a,b,m.lonlat_to_xy(*mouth["inside"]))
    out = {"issue":issue, "age":{}}
    with TemporaryDirectory() as scratch:
        start = time.process_time()
        files = exchange.history(m,root/"bay/sf-bay-delta",Path(scratch),
                                 ac["record_days"],ac["archive_step_h"],ac["max_gap_h"],(grid,obs))
        out["archive_cpu_s"] = time.process_time()-start
        for seed in (110,220):
            start = time.process_time()
            values = exchange.age(m,ts[past],fields["level"][past],side,cfg["bays"],
                                  ac["parcels_per_bay"],np.random.default_rng(seed),files)
            assert len(values) == len(cfg["bays"])
            for row in values:
                assert abs(sum(row[k] for k in ("from_sea","from_other_reach","older_than_record"))-1)<.002
            out["age"][str(seed)] = dict(bays=values,cpu_s=time.process_time()-start)
            print(seed,round(out["age"][str(seed)]["cpu_s"],3),flush=True)
    return out


if __name__=="__main__":
    root,dest=map(Path,sys.argv[1:3])
    result = compare(root, "20261230T2100Z")
    with dest.open("x") as fp:
        json.dump(result,fp,indent=2,allow_nan=False)
        fp.write("\n")
