"""Pair the historical control and hourly trial on precisely the same water."""
import json
import sys
import sqlite3
from pathlib import Path
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"bay_november_20261227"))
sys.path.insert(0,str(HERE.parent/"assimilation"))
from hourly import Hourly
import forecast_origin as driver
from fdmr_runner import assimilation,delta


def run(base,case):
    prior=HERE.parent/"assimilation/conditional-event-results.json"
    event=next(e for e in json.loads(prior.read_bytes())["events"] if e["case"]==case)
    def stamp(v):
        return int(v) if isinstance(v,(int,float)) else driver.utc_stamp(v)
    begin,end=map(stamp,(event["origin"],event["end"]))
    original=driver.paired
    trial={}
    def paired(*args,**kwargs):
        ref=original(*args,**kwargs)
        with patch.object(driver,"Assimilation",Hourly):
            trial.update(original(*args,**kwargs))
        for k in ["free","records"]:
            assert trial["prediction_sha256"][k]==ref["prediction_sha256"][k]
        assert trial["pairing"]["analysis_observation_cutoff"]==begin
        assert trial["pairing"]["identical_before_analysis"]
        return ref
    with patch.object(driver,"paired",paired):
        result=driver.run(base/"region",base/"run",base/"gauges.sqlite","own",21,origin=begin,end=end,
                          warmup_days=7,conditional_observed_boundaries=True,dsstool=base/"runtime/dsstool")
    assert result["free_mass_check"]["interval"]["step_s"]*Hourly.steps_per_hour==3600
    assert result["forecast_hours"]==336
    settings=assimilation.settings(delta.load(base/"region"))
    db=sqlite3.connect((base/"gauges.sqlite").as_uri()+"?mode=ro&immutable=1",uri=True)
    last={}
    for site in settings["held_out"]:
        name=site.get("name") or site["site"]
        assert site["parameter"]=="specific_conductance"
        last[name]=db.execute("SELECT o.t,o.value,s.unit FROM obs o JOIN series s ON o.series_id=s.id WHERE s.source=? AND s.site=? AND s.parameter=? AND o.t>=? AND o.t<=? AND o.value IS NOT NULL ORDER BY o.t DESC LIMIT 1",
                               (site["source"],site["site"],site["parameter"],begin-21600,begin)).fetchone()
    db.close()
    keys=("rows","analysis","pairing","prediction_sha256","free_mass_check","analysis_mass_check")
    out={k:result[k] for k in ("origin","end","held_out","own_water_sha256","region_sha256","observation_store_sha256","effective_inputs_sha256")}
    out.update(hold=last,case=case,control={k:result[k] for k in keys},candidate={k:trial[k] for k in keys})
    out["sources"]={p.name:driver.file_digest(p) for p in [Path(__file__),Path(driver.__file__),HERE.parent/"bay_november_20261227/hourly.py",prior]}
    Path(case+".json").write_text(json.dumps(out,allow_nan=False,indent=2)+"\n")


if __name__=="__main__":
    run(Path(sys.argv[1]).resolve(),sys.argv[2])
