"""Check forecast handovers against the correct source and publication clocks."""
from pathlib import Path
from types import SimpleNamespace
import json

import numpy as np
import pytest

from fdmr_runner import tidal_scores
from fdmr_runner.tidal_window import DAY, STEP, continuation, plan


def stage(site):
    return {"site":site,"source":"port","forecast":True}


def fixture(ends):
    def query(source,site,field,start,end):
        assert source=="port"
        if field=="water_level":
            result=[(t,float(np.sin(t/7200))) for t in range(-20*DAY, STEP, STEP)]
        elif field in ("water_level_forecast","tide_prediction"):
            result=[(t,0.8) for t in range(0, ends[site]+1, STEP)]
        else:
            raise ValueError("Unknown field")
        return [(t,v) for t,v in result if start<=t<=end]
    return query


def test_keep_secondary_endpoint_and_start_after_provider():
    first = 2*DAY
    short = first-3*STEP
    query = fixture({"a":first,"b":short})
    end, read, notes = plan([stage("a"), stage("b")],query,0,harmonic=True)
    assert end==15*DAY and any("holds" in line for line in notes)
    key=("port","b","water_level_forecast")
    sampled=read(*key,0,first+STEP)
    assert sampled[:-2]==query(*key,0,short)
    assert sampled[-2]==(first,0.8)
    assert sampled[-1][0]==first+STEP and abs(sampled[-1][1]-.8)<.25
    assert read(*key,first+STEP,first+5*STEP)[0]==sampled[-1]
    assert read("port","b","water_level",-DAY,end)==query("port","b","water_level",-DAY,end)


def test_no_fake_tide_for_strait_or_astronomy():
    stages=[stage("a"),stage("b")]
    query=fixture({"a":4*DAY,"b":5*DAY})
    end,read,notes=plan(stages,query,0)
    assert end==4*DAY and not notes
    for row in stages:
        row.pop("forecast")
        row["forecast_from"]={"site":row["site"],"source":"port","quantity":"tide_prediction"}
    end,read,notes=plan(stages,query,0,harmonic=True)
    assert end==4*DAY and not notes


def test_missing_support_and_gap_guard():
    end,_,notes=plan([stage("a"),stage("b")],fixture({"a":2*DAY,"b":DAY}),0,harmonic=True)
    assert end==DAY
    assert not any(line.startswith("b ") for line in notes)
    with pytest.raises(ValueError):
        plan([],fixture({}),0)
    levels=[(i,2.) for i in range(-30*DAY,1,STEP)]
    assert not continuation(levels[:-6],0,(DAY,1),3*DAY)
    assert not continuation(levels[:-60]+levels[-5:],0,(DAY,1),3*DAY)
    assert not continuation(levels[-17:],0,(DAY,1),3*DAY)
    assert not continuation(levels,0,(DAY,np.nan),3*DAY)


def test_fortnight_clock_and_actual_short_end(tmp_path: Path, monkeypatch):
    folder=tmp_path/"geometry"
    folder.mkdir()
    (folder/"tidal.json").write_text(json.dumps({"elements":[{"name":"reach"}]}))
    station=SimpleNamespace(channel="reach",field="level",site="id")
    cutoff=DAY+113
    def load(frames):
        monkeypatch.setattr(tidal_scores.ledger,"series",lambda *a:(DAY,STEP,np.ones((frames,1))))
        return tidal_scores.predictions(tmp_path,{"time":{}},[station],cutoff)["id"]
    full=load(15*96)
    assert len(full)==14*96 and full[0][0]==DAY+STEP and full[-1][0]==15*DAY
    assert len(load(4*96+1))==4*96
