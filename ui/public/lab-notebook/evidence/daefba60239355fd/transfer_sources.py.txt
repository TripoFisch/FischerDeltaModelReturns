"""Verify metadata and check instrument signs before measuring lateral transfer error."""
import json
from pathlib import Path
import re
import sys
from unittest.mock import patch

import numpy as np
import meter_audit
from get_transfer import STARTS,GROUPS,requests,sha
from direction import coverage
from gate_check import write
from freeze_transfer import STATIONS,ROOT

ARCHIVED = ROOT/"fork_downstream_20261231"
SLOUGHS = ("SUT","SSS","MIR","RYF","SGG")


def metadata(sites):
    prior = {"fork":ROOT/"sutter_meter_coverage_20261230"/"paired.json",
             "down":ARCHIVED/"signs.json","main":ROOT/"fork_inflow_20261231"/"pages.json"}
    parsed = {}
    for group,names in GROUPS.items():
        for s in names:
            name = s+".html"
            src = sites[group]/name
            if group in prior:
                earlier = json.loads(prior[group].read_bytes())
                token = earlier.get("pages",earlier)[name]["sha256"]
                assert sha(src)==token
            text = " ".join(re.sub(r"<[^>]+>"," ",src.read_text()).split())
            assert "Station ID "+s in text
            if s=="DLC":
                assert "DELTA CROSS CHANNEL" in text
            if s=="GSS":
                assert "GEORGIANA SLOUGH" in text
            xy = [float(re.search(k+" (-?[.0-9]+)",text).group(1)) for k in ("Longitude","Latitude")]
            assert -122.<xy[0]<-121.4 and 38.<xy[1]<38.6
            parsed[s] = dict(channel=STATIONS[s],coordinates=xy,sha256=sha(src))
    return parsed


def instruments(day,t,source):
    assert day in STARTS
    records = {}
    for group,names in GROUPS.items():
        packet = json.loads((source/(day+"-"+group+".json")).read_bytes())
        with patch.object(meter_audit,"SITES",names):
            values,_ = meter_audit.parse(packet,t)
        records.update(values)
    assert set(records)=={(s,k) for s in STATIONS for k in (1,20,21)}
    return records


def run(out,source,meter,down,main):
    cases = json.loads((out/"receipt.json").read_bytes())
    info = metadata(dict(fork=meter,down=down,main=main,other=source))
    files = {f:dict(sha256=sha(source/f),url=u) for f,u in requests()}
    rows = []
    for day in STARTS:
        receipt = cases[day]
        t = np.arange(receipt["first"]+900,receipt["last"]+1,900)
        assert len(t)==receipt["n"]
        obs = instruments(day,t,source)
        for s in STATIONS:
            z,q,v = (obs[s,k] for k in (1,20,21))
            good = np.isfinite(z+q+v)
            strong = good & (abs(q)>5.) & (abs(v)>.05)
            conflicts = (q*v<0) & strong
            m = None
            if s in ("MIR","SGG","RYF"):
                upstream = "MIR" if s=="RYF" else s
                delta = obs[upstream,1]-obs["RYF",1]
                ok = good&np.isfinite(delta)
                if coverage(ok):
                    m = float(np.mean((delta[ok]-delta[ok].mean())*(q[ok]-q[ok].mean())))
            rows.append(dict(start=day,station=s,n_valid=int(good.sum()),strong=int(strong.sum()),
                             conflicts=int(conflicts.sum()),mean_product=m))
    write(out/"signs.csv",rows)
    (out/"sources.json").write_text(json.dumps(dict(stations=info,pages=files),indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    run(*(Path(p) for p in sys.argv[1:]))
