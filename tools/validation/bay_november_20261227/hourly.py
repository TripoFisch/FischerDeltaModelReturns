"""Experimental equal-time salinity initialization. No production setting changes."""
from pathlib import Path
import json
import math
import sys

import numpy as np

from fdmr_plugins.transport.assimilate import Assimilation, innovation


def paired_hours(records, model, measured, end, window, steps):
    """Return pairs for occupied hours of (end-window, end], with no interpolation."""
    if steps <= 0 or window < steps or window % steps:
        raise ValueError("need a whole number of hours")
    bins = (end - records)//steps
    ok = (bins>=0) & (bins<window//steps) & np.isfinite(model) & np.isfinite(measured)
    count = np.bincount(bins[ok])
    valid = count>0
    def means(x):
        return np.bincount(bins[ok], weights=x[ok])[valid]/count[valid]
    return means(model), means(measured), int(ok.sum())


class Hourly(Assimilation):
    """One model record every five minutes in the fixed archived experiment."""
    steps_per_hour = 12

    def innovations(self, r):
        rows = np.array([k for k in self.model if r-self.window<k<=r],dtype=int)
        expected = self.window//self.steps_per_hour
        details = []
        out = np.full(len(self.points),np.nan)
        for j,point in enumerate(self.points):
            m,o,n = paired_hours(rows,np.array([self.model[k][j] for k in rows]),
                                 self.observed[rows,j],r,self.window,self.steps_per_hour)
            row = {"name":point[0],"readings":n,"occupied_hours":len(o)}
            if len(o) and len(o)>=self.min_share*expected:
                mm,oo = float(m.mean()),float(o.mean())
                d = innovation(mm,oo,self.space,self.base)
                ratio = math.log(oo/mm) if mm>0 and oo>0 else math.inf
                row.update(model=round(mm,2),measured=round(oo,2))
                if abs(ratio)>self.max_innovation:
                    row["left_out"]="beyond the largest innovation"
                elif not np.isfinite(d):
                    row["left_out"]="at or below the base"
                else:
                    out[j]=d
                    row["innovation"]=round(d,6)
            else:
                row["left_out"]="too few hours"
            details.append(row)
        return out,details


def trial(base):
    from unittest.mock import patch
    here = Path(__file__).resolve().parent
    sys.path.insert(0,str(here.parent/"assimilation"))
    import forecast_origin as driver
    reference = json.loads((here.parent/"bay_marsh_20261227/november.json").read_bytes())
    assert reference["free_mass_check"]["interval"]["step_s"]*Hourly.steps_per_hour==3600
    with patch.object(driver,"Assimilation",Hourly):
        result=driver.run(base/"region",base/"20261119T1200Z-asof",base/"gauges.sqlite",
                          "own",21,dsstool=base/"runtime/dsstool")
    for key in ("origin","end","own_water_sha256","effective_inputs_sha256","held_out",
                "settings","observation_store_sha256","region_sha256"):
        assert reference[key]==result[key],key
    for key in ("records","free"):
        assert reference["prediction_sha256"][key]==result["prediction_sha256"][key]
    assert result["pairing"]["analysis_observation_cutoff"]==reference["origin"]
    assert result["pairing"]["identical_before_analysis"]
    keep = ("origin","end","own_water_sha256","held_out","analysis","prediction_sha256",
            "pairing","free_mass_check","analysis_mass_check","rows","held_out_by_station")
    trial = {k:result[k] for k in keep}
    trial["verified_effective_inputs"]=len(result["effective_inputs_sha256"])
    trial["source_sha256"]=driver.file_digest(Path(__file__))
    Path("hourly.json").write_text(json.dumps(trial,indent=2,allow_nan=False)+"\n")


if __name__=="__main__":
    trial(Path(sys.argv[1]).resolve())
