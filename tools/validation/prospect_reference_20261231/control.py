"""Operate the native hydraulic network on precisely six open development archives."""
from datetime import datetime, timezone
from pathlib import Path
import copy
import json
import pickle
import sys

import h5py
import numpy as np

from fdmr_plugins.dsm2 import network, operate, qual_driver
from fdmr_plugins.dsm2.fields import tidefile_start, interval_s
from fdmr_plugins.dsm2.operated_quality import clock_of
from fdmr_plugins.transport import state
from fdmr_runner.shadow import expand

from shear_score import W, CASES, digest

DAYS = ("08-19", "09-03", "10-03", "10-18", "11-02", "11-19")
ARCHIVE = "20261119T1200Z-asof/output/hist_fc_mss.h5"


def opened(day):
    if day not in DAYS:
        raise ValueError("Not a permitted development launch")
    water = (W if day == "11-19" else W/day)/"network.pickle"
    assert digest(water) == CASES[day]["water_sha256"]
    with water.open("rb") as stream:
        grid, history, _, stages = pickle.load(stream)
    ticks = clock_of(grid, history)
    assert len(ticks) == 6049 and np.all(np.diff(ticks) == 300)
    assert ticks[-1] == CASES[day]["last"] and ticks[0] < CASES[day]["issue"]
    return ticks, grid, history, stages


def origin(tf, ticks):
    with h5py.File(tf, "r") as h:
        ds = h["hydro/data/channel flow"]
        start = tidefile_start(ds.attrs["start_time"][0])
        assert interval_s(ds.attrs["interval"][0]) == 300
        first = int((ticks[0]-start)//300)
        assert first >= 0 and start+first*300 == ticks[0] and first+len(ticks) <= len(ds)
    return first


def initial(tf, ticks, grid, old, z):
    net, run = network.read(tf, origin(tf,ticks), 2)
    assert grid.channel_ids[:551] == net.channel_ids
    diff = max(np.max(abs(z[j][0] - np.asarray(init[0], np.float32)))
               for j,init in enumerate(run.initial[1]))
    source = np.max(abs(run.qext[0].astype(np.float32)-old.qext[0]))
    return dict(initial_level_m=float(diff), initial_source_m3s=float(source),
                original_pools=len(net.pools), mccormack="mccormack_williamson" in net.pool_names)


def project(base, ticks, grid, intervention=None):
    tf = base/ARCHIVE
    first = origin(tf, ticks)
    net, run = network.read(tf, first, len(ticks)-1)
    net, run, op, specs = operate.prepare(tf, net, run, first, str(base/"runtime/dsstool"))
    net, run = copy.deepcopy((net, run))
    expand(net, run, op, base/"region", datetime.fromtimestamp(int(ticks[0]),timezone.utc).date())
    assert net.channel_ids == grid.channel_ids and len(net.channels) == 553
    assert run.t0 == ticks[0] and run.dt == 300 and run.theta == .6
    assert list(net.pool_names) == list(grid.pool_names)
    if intervention is not None:
        intervention(net, run, op, specs)
    op.sv = operate.solver(net, run, specs)
    operate.run_up(op, tf, first)
    z, _, e, p = operate.simulate(op, run, specs, first, points=True)
    sizes = operate.pool_sizes(net, specs)
    w = state.from_solver(net, run, e, p, sizes, qual_driver.qext_pools(grid))
    return net, run, w, p, e, z, sizes


def verify(day, base, historical, out):
    ticks, grid, old, levels = opened(day)
    diff = initial(historical, ticks, grid, old, levels)
    same = initial(base/ARCHIVE, ticks, grid, old, levels)
    assert same["initial_level_m"] == same["initial_source_m3s"] == 0.
    net, run, w, p, e, _, sizes = project(base, ticks, grid)
    for attr in ("flow", "volume", "opening_flow"):
        np.testing.assert_array_equal(getattr(w,attr),getattr(old,attr))
    for a,b in zip(p.z,levels,strict=True):
        np.testing.assert_array_equal(a,b)
    # delta-clock-pools-20261230 identified a discrepancy in direct external
    # flows at Clifton Court. Check BOTH exports without touching the solve.
    columns = qual_driver.qext_pools(grid)
    differences = w.qext != old.qext
    assert not np.any(differences[:, columns < 0])
    assert {net.pool_names[j] for j in columns[columns>=0]} == {"clifton_court"}
    historical_export = copy.copy(run)
    historical_export.pool_qext_theta = None
    previous = state.from_solver(net, historical_export, e, p, sizes, columns)
    np.testing.assert_array_equal(old.qext, previous.qext)
    np.testing.assert_array_equal(old.pool_volume,previous.pool_volume)
    # Only the reconstructed initial volume depends on the pump export.
    np.testing.assert_array_equal(old.pool_volume[1:],w.pool_volume[1:])
    np.testing.assert_array_equal(old.pool_volume[0,1:],w.pool_volume[0,1:])
    result = dict(day=day, water=CASES[day]["water_sha256"], clock=[int(ticks[0]), int(ticks[-1])],
                  historical_probe=diff, matched_probe=same,
                  matching=["stage", "flow", "volume", "opening_flow", "pool_volume",
                            "all non-pool external sources", "original direct pump time convention"],
                  initial_export_m3=float(w.pool_volume[0,0]-old.pool_volume[0,0]),
                  records=len(ticks), channels=len(net.channels), divided_steps=len(p.flow_parts),
                  new_pump_export_count=int(differences.sum()),
                  new_pump_export_max_m3s=float(np.max(abs(w.qext-old.qext))))
    if not result["initial_export_m3"]:
        del result["initial_export_m3"]
    with (out/(day+".json")).open("x") as f:
        json.dump(result,f,indent=2,allow_nan=False)
        f.write("\n")
    print(day,result["divided_steps"],result["new_pump_export_count"],flush=True)


if __name__ == "__main__":
    for label in sys.argv[4:]:
        verify(label,*(Path(x) for x in sys.argv[1:4]))
