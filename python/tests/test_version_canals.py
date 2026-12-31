"""A dependent canal must receive the water of the selected network version."""
from datetime import datetime
import json
from pathlib import Path
from types import SimpleNamespace

import fdmr_py
import numpy as np
import pytest

from fdmr_plugins import canal
from fdmr_runner import canals, publish, version_canals
from fdmr_runner.native.reach import Reach

REGION = Path(__file__).resolve().parents[2]/"regions"/"sf-bay-delta"
NOW = "2026-01-16T00:15Z"


def read(path):
    return json.loads(path.read_bytes())


def put(path, data):
    path.write_text(json.dumps(data),encoding="utf8")


def issue(tmp_path, *, defect=None, speed=50.):
    """A non-hourly start followed by a complete second day and four exports."""
    cfg = canals.load(REGION)
    geometry, _, _ = canal.geometry(cfg,read(REGION/"canals.json"))
    outlets = [{k:p[k] for k in ("export","node")} for p in geometry["inlets"]]
    donor = tmp_path/"network"
    (donor/"geometry").mkdir(parents=True)
    (donor/"water").mkdir()
    exports = [{"name":p["export"], "node":i+1} for i,p in enumerate(outlets)]
    n = len(exports)
    geom = dict(reach="water", dims=1, network=True,
                nodes=[{"id":i} for i in range(n+1)], exports=exports,
                elements=[{"up":0,"down":i+1} for i in range(n)])
    if defect=="duplicated":
        exports.append(exports[0])
    if defect=="shared":
        exports[1]["node"] = exports[0]["node"]
    if defect=="aggregate":
        exports.append({"name":"other", "node":1})
    if defect=="absent":
        exports.pop()
    if defect=="topology":
        geom["elements"][0]["down"] = n+5
    put(donor/"geometry/water.json",geom)
    start = "2026-01-15T22:15Z"
    t = int(datetime.fromisoformat(start.replace("Z","+00:00")).timestamp())
    days = ["2026-01-15","2026-01-16"]
    for j,(day,steps) in enumerate(zip(days,(7,96),strict=True)):
        stem = str(donor/"water"/day)
        fdmr_py.write_field_file(stem+".fdf","water",1,n,1,steps,t,900,
                                 [("area","m2",True,[10.]*(n*steps))])
        flows = [speed]*((n+1)*steps)
        if defect=="negative":
            flows[1] = -1.
        if defect=="missing":
            flows[1] = float("nan")
        unit = "kg" if defect=="unit" else "m3/s"
        fdmr_py.write_field_file(stem+".nodes.fdf","water:nodes",1,n+1,1,steps,t,900,
                                 [("export",unit,True,flows)])
        label = "other:quality" if defect=="label" else "water:quality"
        shift = 900 if defect=="clock" else 0
        units = "mS/cm" if (defect=="units" and j) or defect=="wrong" else "uS/cm"
        ec = [450.]*(n*steps)
        if defect=="chemistry":
            ec[0] = float("nan")
        fdmr_py.write_field_file(stem+".quality.fdf",label,1,n,1,steps,t+shift,900,
                                 [("ec",units,True,ec), ("bed_mud","kg/m2",True,[7.]*(n*steps))])
        t += steps*900
    source = dict(id="water", network=True, dims=1, layers=1, elements=n,kind="1d-tidal-network",
                  fields=["area"], quality_fields=["ec","bed_mud"], bed_fields=["bed_mud"],
                  now=NOW, time=dict(start=start,days=days,step_s=900),
                  certainty=np.linspace(1.,.5,103).tolist(),flow_source="donor")
    put(donor/"reach.json",source)
    joint = {"from":"water","to":canal.REACH,"outlets":outlets}
    consumer = dict(id=canal.REACH,kind=canal.KIND,network=True,now=NOW)
    index = dict(region="test",cycle=NOW,time=source["time"],version="variant",now=NOW,
                 reaches=[source,consumer],handoffs=[joint])
    return donor,index


def derived(tmp_path, donor, index):
    out = version_canals.derive(REGION,donor,tmp_path/"fresh",index,"variant","water")
    return Reach(out,index,read(out/"reach.json"))


def test_genuine_donor_clock_and_source_receipt(tmp_path):
    donor,index = issue(tmp_path)
    out = derived(tmp_path,donor,index)
    assert out.entry["quality_fields"]==["ec"]
    assert out.entry["time"]["start"]=="2026-01-15T23:00Z"
    assert out.entry["certainty"]==index["reaches"][0]["certainty"][3::4]
    assert len(out.entry["certainty"])==25
    audit = out.entry["canal_source"]
    assert (audit["version"], audit["reach"], audit["now"])==("variant","water",NOW)
    assert len(audit["intake_files_sha256"])==64
    assert set(audit["slots"])=={s["export"] for s in out.geometry["inlets"]}
    block = out.days["quality","2026-01-16"]
    col = block.layout.column("ec")
    values = col.decode(block.layout.raw(block.path.read_bytes(),col))
    assert np.isnan(values).any() and np.isfinite(values).any()
    np.testing.assert_allclose(values[np.isfinite(values)],450.)
    assert "bed_mud" not in out.entry["quality_fields"]
    assert not (donor/canal.REACH).exists()


def test_zero_pump_supplies_no_known_chemistry(tmp_path):
    donor,index = issue(tmp_path,speed=0.)
    out = derived(tmp_path,donor,index)
    for family,field in (("quality","ec"),("flow","flow_up")):
        day = out.days[family,"2026-01-16"]
        values = day.layout.frame(day.path.read_bytes(),0)[field]
        if family=="flow":
            np.testing.assert_array_equal(values,0.)
        else:
            assert np.isnan(values).all()


@pytest.mark.parametrize("defect",["duplicated","shared","absent","topology","unit","clock",
                                   "negative","missing","label","units","chemistry","wrong","aggregate"])
def test_corrupt_donor_cannot_supply_a_variant(tmp_path, defect):
    donor,index = issue(tmp_path,defect=defect)
    with pytest.raises(ValueError):
        derived(tmp_path,donor,index)
    assert not (tmp_path/"fresh"/"latest").exists()


def test_ambiguous_or_stale_dependency_is_an_error(tmp_path):
    donor,index = issue(tmp_path)
    region = SimpleNamespace(handoffs=index["handoffs"])
    assert version_canals.dependency(region,index,{"river"}) is None
    assert version_canals.dependency(region,index,{"water"})=="water"
    with pytest.raises(ValueError):
        version_canals.dependency(region,index,{"water",canal.REACH})
    index["handoffs"][0]["outlets"][0]["node"]+=1
    with pytest.raises(ValueError,match="outlet"):
        derived(tmp_path,donor,index)
    index["reaches"][1]["now"]="2025-01-01T00:00Z"
    with pytest.raises(ValueError,match="stale"):
        derived(tmp_path,donor,index)


def test_failed_donor_leaves_reference_without_false_alt(tmp_path):
    donor,index = issue(tmp_path,defect="clock")
    versions = {"base":{"name":"Base","about":"test"}, "candidate":{"name":"Trial","about":"test"}}
    region = SimpleNamespace(versions={"versions":versions,"default":"base"},
                             reaches=index["reaches"],handoffs=index["handoffs"])
    baseline = tmp_path/"base"
    baseline.mkdir()
    sentinel = baseline/"sentinel"
    sentinel.write_bytes(b"reference")
    problems = []
    publish.publish_versions(region,REGION,baseline,index,{"candidate":[donor]},None,problems)
    assert "left out" in problems[0]["step"]
    assert [r["id"] for r in index["versions"]["list"]]==["base"]
    assert sentinel.read_bytes()==b"reference"
    assert not (baseline/"versions"/"candidate").exists()
