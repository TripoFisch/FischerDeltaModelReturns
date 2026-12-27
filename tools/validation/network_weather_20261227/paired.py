"""Compare two input paths on identical historical drivers and a frozen 48-hour extension.

No date beyond the join may supply a measurement. Nothing is published.
"""

from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import fdmr_py
import numpy as np

from fdmr_plugins import open_network
from fdmr_plugins.open_network.salt import fixed_chloride
from fdmr_plugins.open_network.rules import SurgeBarrier
from fdmr_runner import network_run as nr
from inventory import HASH, HERE, ROOT, DAY, JUNCTIONS, load, inventory, save

START = int(datetime(2026, 12, 16, tzinfo=timezone.utc).timestamp())
JOIN = START + 11 * DAY + 9 * 3600
END = JOIN + 2 * DAY
WARM = START + 7 * DAY
GRID = np.arange(WARM + 900, END + 1, 900)
REGIONS = ("bosporus", "venice-lagoon")
CONTROL = json.loads((HERE / "original.json").read_bytes())
INVENTORY = json.loads((HERE / "inventory.json").read_bytes())


def candidate(site):
    return {"source": "ispra", "site": site, "forecast": True, "modelled_runoff": True}


def digest(p):
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


class Snapshot:
    def __init__(self, path):
        capture = load(path)
        drivers, counts = inventory(capture)
        assert counts == INVENTORY["drivers"] and HASH == INVENTORY["sha256"]
        self.data = {}
        for key, rows in drivers.items():
            ahead = key[-1].endswith("_forecast")
            self.data[key] = [
                SimpleNamespace(t=t, value=v, tag=tag)
                for t, v, fetched, tag, unit in rows
                if (JOIN < t <= END if ahead else t <= JOIN)
            ]

    def latest(self, source, site, quantity):
        row = self.data[source, site, quantity][-1]
        assert row.t == JOIN
        return row.t, row.value

    def values(self, source, site, quantity, start, end, present=True):
        return [v for v in self.data[source, site, quantity] if start <= v.t < end]

    def runoff(self, site, clock, theta):
        # The stored hydrograph has hourly resolution. Compute a separate
        # linear interpolation using the fraction through each hour.
        rows = self.data["ispra", site, "discharge"] + self.data["ispra", site, "discharge_forecast"]
        samples = {v.t: v for v in rows if START <= v.t <= END}
        assert list(samples) == list(range(START, END + 1, 3600))
        q = np.array([v.value for v in samples.values()])
        hour, sec = np.divmod((clock - START).astype(np.int64), 3600)
        v = q[hour] + (q[np.minimum(hour + 1, len(q) - 1)] - q[hour]) * sec / 3600
        tags = Counter(v.tag or "unlabelled" for v in samples.values())
        return v[:-1] + theta * (v[1:] - v[:-1]), dict(tags)


def stats(v):
    return dict(
        n=int(v.size),
        low=float(v.min()),
        median=float(np.median(v)),
        high=float(v.max()),
        mean=float(v.mean()),
    )


def maxabs(v):
    return float(np.max(np.abs(v), initial=0.0))


def check_input(slug, store, d, trial):
    run = d.run
    assert run.t0 == START and run.t0 + run.steps * run.dt == END
    clock = START + np.arange(run.steps + 1) * int(run.dt)
    inflows = {}
    receipt = {}
    for idx, values in run.inflow:
        node = d.net.node_ids[idx]
        assert node not in inflows
        site = JUNCTIONS[slug][node]
        spec = INVENTORY["regions"][slug]["junctions"][node]["routed_assumptions"]
        expect, qualifiers = store.runoff(site, clock, run.theta)
        actual = np.asarray(values)
        assert np.isfinite(actual).all()
        err = maxabs(actual - expect) if trial else maxabs(actual)
        assert err <= 1e-7 and (actual.min() > 0 if trial else err == 0)
        assert actual.max() <= spec.get("max_flow_m3_s", np.inf) + 1e-9
        report = dict(site=site, error=err, qualifiers=qualifiers)
        for name, lo, hi in (("history", WARM, JOIN), ("extension", JOIN, END)):
            k = (clock[1:] > lo) & (clock[1:] <= hi)
            v = actual[k]
            report[name] = dict(
                **stats(v),
                volume_m3=float(v.sum() * run.dt),
                daily_ranges=[
                    float(np.ptp(v[(clock[1:][k] - lo - 1) // DAY == day]))
                    for day in range((hi - lo + DAY - 1) // DAY)
                ],
            )
        receipt[node] = report
        inflows[node] = np.interp(GRID, clock[1:], actual)
    assert set(inflows) == set(JUNCTIONS[slug])
    return receipt, inflows


def read_files(pub, expected):
    geo = json.loads((pub / "geometry" / "tidal.json").read_bytes())
    nodes = [node["name"] for node in geo["nodes"]]
    entry = json.loads((pub / "reach.json").read_bytes())
    result = dict(closed=entry["run"]["barrier_closings"], max_file_error=0.0, max_bound=0.0, min_depth=1e20)
    assert "ri_e" in entry["quality_fields"]
    first = 0
    for day in entry["time"]["days"]:
        path = pub / "tidal" / day
        name, _, n, _, count, start, step, fields = fdmr_py.read_field_file(str(path) + ".nodes.fdf")
        assert name == "tidal:nodes" and step == 900
        sel = slice(first, first + count)
        np.testing.assert_array_equal(start + np.arange(count) * step, GRID[sel])
        v = next(v for k, u, v in fields if k == "inflow" and u == "m3/s")
        decoded = np.asarray(v).reshape(count, n)
        target = np.zeros_like(decoded)
        for node, values in expected.items():
            target[:, nodes.index(node)] = values[sel]
        # Compact signed integers with one reserved code. Both ends of
        # the codec use float32. Include those two roundings in the bound.
        bound = float(np.ptp(target) / 131068 + 2 * np.finfo(np.float32).eps * maxabs(target))
        error = maxabs(decoded - target)
        assert error <= bound + 1e-12, (error, bound)
        result["max_file_error"] = max(result["max_file_error"], error)
        result["max_bound"] = max(result["max_bound"], bound)
        for suffix in (".fdf", ".quality.fdf"):
            _, _, _, _, num, t0, dt, series = fdmr_py.read_field_file(str(path) + suffix)
            assert (num, t0, dt) == (count, start, step)
            for key, unit, vals in series:
                if key in ("flow_up", "flow_down", "area", "level", "depth", "salinity"):
                    assert np.isfinite(vals).all(), key
                if key == "depth":
                    assert min(vals) >= 0
                    result["min_depth"] = min(result["min_depth"], float(min(vals)))
        first += count
    assert first == len(GRID) and result["min_depth"] < 1e20
    return result


def run_case(slug, store, trial, native=False):
    region = ROOT / "regions" / slug
    for name, h in CONTROL[slug]["files"].items():
        if name != "tidal.toml":
            assert digest(region / name) == h
    load_region = open_network.load
    simulate_network = open_network.simulate
    state = {"barriers": {}}
    original = SurgeBarrier.settings

    def observe(rule, t, node_z, levels, gate):
        values = original(rule, t, node_z, levels, gate)
        events = state["barriers"].setdefault(gate.id, [])
        if not events or events[-1][1] != rule.shut:
            events.append([int(t), bool(rule.shut)])
        return values

    def setup(*args, **kwargs):
        cfg, built = load_region(*args, **kwargs)
        for j in cfg["junctions"]:
            node = j["id"]
            if node in JUNCTIONS[slug]:
                src = CONTROL[slug]["inputs"][node]
                route = candidate(src["site"])
                assert j["inflow"] in (src, route)
                if trial and native:
                    assert j["inflow"] == route
                else:
                    j["inflow"] = route if trial else src
        return cfg, built

    def simulate(d, **kwargs):
        state["inputs"], state["expected"] = check_input(slug, store, d, trial)
        state["stage"] = d.run.stage
        state["where"] = d.stations
        state["out"] = simulate_network(d, **kwargs)
        return state["out"]

    with (
        TemporaryDirectory() as tmp,
        patch.object(nr, "DAYS_BACK", 4),
        patch.object(SurgeBarrier, "settings", observe),
        patch.object(nr, "station_checks", return_value=[]),
        patch.object(nr.writer, "swap_link"),
        patch.object(nr.writer, "prune_folders"),
        patch.object(open_network, "load", setup),
        patch.object(open_network, "simulate", simulate),
    ):
        pub = nr.run(region, store, Path(tmp))
        state["files"] = read_files(pub, state.pop("expected"))
    return state


def pair(slug, store, native=False):
    left = run_case(slug, store, False)
    right = run_case(slug, store, True, native)
    assert left["stage"] == right["stage"] and left["where"] == right["where"]
    a, b = left["out"], right["out"]
    gates_identical = (
        a["gates"] == b["gates"]
        and left["files"]["closed"] == right["files"]["closed"]
        and left["barriers"] == right["barriers"]
    )
    cfg, _ = open_network.load(ROOT / "regions" / slug, "tidal")
    upper = float(nr.salinity_from_chloride(max(fixed_chloride(s) for s in cfg["salt"]["boundary"].values())))
    for out in (a, b):
        assert np.array_equal(out["times"], np.arange(START + 900, END + 1, 900))
        assert all(
            np.isfinite(out[key]).all()
            for key in ("end_q", "node_z", "ch_level", "ch_area", "gate_q", "pool_q")
        )
        for key in ("ch_conc", "pool_c"):
            sal = nr.salinity_from_chloride(out[key])
            assert sal.min() >= -0.001 and sal.max() <= upper + 0.001
    result = dict(
        original=left["inputs"],
        routed=right["inputs"],
        original_files=left["files"],
        routed_files=right["files"],
        gate_settings_unchanged=gates_identical,
        original_gate_state_changes=left["barriers"],
        routed_gate_state_changes=right["barriers"],
        stages_unchanged=True,
        stations_unchanged=True,
        source_max_psu=upper,
    )
    for label, lo, hi in (("history", WARM, JOIN), ("extension", JOIN, END)):
        sel = (a["times"] > lo) & (a["times"] <= hi)
        z = {site: maxabs(u[sel] - b["stations"][site][sel]) for site, u in a["stations"].items()}
        before, after = (nr.salinity_from_chloride(out["ch_conc"][sel]) for out in (a, b))
        result[label] = dict(
            n=int(sel.sum()),
            max_station_change_m=z,
            max_node_change_m=maxabs(a["node_z"][sel] - b["node_z"][sel]),
            original_psu=stats(before),
            routed_psu=stats(after),
            mean_abs_salinity_change=float(np.abs(after - before).mean()),
            max_salinity_change=maxabs(after - before),
            level_check=max(z.values(), default=0) <= 0.05,
        )
    history = (a["times"] > WARM) & (a["times"] <= JOIN)
    stations = {
        site: dict(
            original=a["stations"][site][history].tolist(), routed=b["stations"][site][history].tolist()
        )
        for site in a["stations"]
    }
    result["engineering_pass"] = gates_identical and all(
        result[k]["level_check"] for k in ("history", "extension")
    )
    return result, stations


if __name__ == "__main__":
    archive = Snapshot(Path(sys.argv[1]))
    results = {}
    for slug in REGIONS:
        print(slug, flush=True)
        result, stations = pair(slug, archive, "--native" in sys.argv)
        print(result["history"], result["extension"], flush=True)
        results[slug] = result
        if stations:
            path = Path(sys.argv[1]).parent / (slug + "-levels.json")
            if not path.exists():
                with path.open("x") as stream:
                    json.dump(stations, stream)
            else:
                assert json.loads(path.read_bytes()) == stations
    passed = all(r["engineering_pass"] for r in results.values())
    save(
        "paired",
        dict(
            sha256=HASH,
            start=START,
            warm_up_end=WARM,
            join=JOIN,
            end=END,
            regions=results,
            engineering_pass=passed,
        ),
    )
    print("Joint gate and level checks passed:", passed)
