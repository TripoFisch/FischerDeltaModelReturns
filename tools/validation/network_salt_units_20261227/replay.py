"""Paired historical driver replay. Never reads station checks or publishes a live cycle."""

import gzip
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import fdmr_py
import numpy as np
from fdmr_plugins import open_network
from fdmr_runner import network_run as nr
from drivers import selection, START, END, DAY
from salt_audit import HERE, ROOT, THREE, original, save, read

HASH = "fe3ff6306aaf33d88a787aa21201f38a6b6c875b5f36a887be12af5efd6d68ab"
TARGET = np.arange(START + 7 * DAY + 900, END + 1, 900)
FACTOR = 1000 / 1.80655


class Archive:
    """Only the frozen drivers. No access to other cycles or station outcomes."""

    def __init__(self, path):
        raw = path.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == HASH
        data = json.loads(gzip.decompress(raw))
        assert data["start"] == START and data["end"] == END
        self.rows = {}
        self.summary = dict(sha256=HASH, captured=data["captured"], start=START, end=END, series=[])
        for r in data["records"]:
            rows = r.pop("readings")
            key = (r["source"], r["site"], r["quantity"])
            assert key not in self.rows and (rows or r["quantity"] == "precipitation")
            assert all(t <= END and f <= data["captured"] and np.isfinite(v) for t, v, f in rows)
            self.rows[key] = [SimpleNamespace(t=t, value=v) for t, v, _ in rows]
            if rows:
                t, v, f = zip(*rows)
                r.update(time=[min(t), max(t)], range=[min(v), max(v)], fetched=[min(f), max(f)])
            digest = hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()
            self.summary["series"].append(dict(**r, n=len(rows), sha256=digest))
        assert set(self.rows) == set(selection())

    def latest(self, source, site, quantity):
        row = self.rows[source, site, quantity][-1]
        assert row.t == END
        return row.t, row.value

    def values(self, source, site, quantity, start, end, present=True):
        if quantity in {"water_level_forecast", "tide_prediction"}:
            return []
        return [v for v in self.rows[source, site, quantity] if start <= v.t < end]


def run_case(region, store, salt):
    original_load = open_network.load
    original_write = fdmr_py.write_field_file
    original_simulate = open_network.simulate
    expected = {}

    def load(*args, **kwargs):
        cfg, built = original_load(*args, **kwargs)
        return cfg | {"salt": salt}, built

    def write(*args):
        if args[1] == "tidal:quality":
            for name, _, _, values in args[-1]:
                if name == "salinity":
                    # Capture the solver's values before either encoding pass, including gates.
                    expected.setdefault(args[0], np.asarray(values))
        return original_write(*args)

    out = {}

    def simulate(d, **kwargs):
        assert d.run.t0 == START and d.run.dt * d.run.steps == END - START
        result = original_simulate(d, **kwargs)
        out["fields"] = result  # the publisher resamples these same arrays when necessary
        out["notes"] = list(d.notes)
        return result

    # Use our fixed window. Suppress station evaluation, live links and housekeeping.
    # The runner otherwise asks for discharge at a precipitation-driven catchment
    # before calling the driver. The normal gap tests in drive() still apply.
    with (
        TemporaryDirectory() as tmp,
        patch.object(nr, "DAYS_BACK", 2),
        patch.object(nr, "first_reading", return_value=START),
        patch.object(nr, "station_checks", return_value=[]),
        patch.object(nr.writer, "swap_link"),
        patch.object(nr.writer, "prune_folders"),
        patch.object(open_network, "simulate", simulate),
        patch.object(open_network, "load", load),
        patch.object(fdmr_py, "write_field_file", write),
    ):
        pub = nr.run(region, store, Path(tmp))
        entry = read(pub / "reach.json")
        geom = pub / "geometry" / "tidal.json"
        out["geometry_sha256"] = hashlib.sha256(geom.read_bytes()).hexdigest()
        out["vertical"] = "ri_e" in entry["quality_fields"]
        clocks = []
        records = {}
        out["size"] = []
        out["file_error"] = 0.0
        for day in entry["time"]["days"]:
            p = pub / "tidal" / (day + ".quality.fdf")
            out["size"].append(p.stat().st_size)
            name, _, n, _, steps, t0, dt, fields = fdmr_py.read_field_file(
                str(pub / "tidal" / (day + ".quality.fdf"))
            )
            assert name == "tidal:quality" and dt == 900 and n == entry["elements"]
            assert any(key == "ri_e" for key, _, _ in fields)
            clocks.extend(t0 + dt * np.arange(steps))
            for key, unit, values in fields:
                if key == "salinity":
                    out["file_error"] = max(out["file_error"], maximum(np.asarray(values) - expected[str(p)]))
                if key in ("depth", "salinity"):
                    assert unit == {"depth": "m", "salinity": "psu"}[key]
                    records.setdefault(key, []).append(np.asarray(values).reshape(steps, n))
        np.testing.assert_array_equal(clocks, TARGET)
        out["published"] = {k: np.vstack(v) for k, v in records.items()}
    return out


def maximum(a):
    return float(np.abs(a).max(initial=0.0))


def summary(a):
    return dict(min=float(a.min()), median=float(np.median(a)), max=float(a.max()))


def paired(slug, store, *, precision=False):
    region = ROOT / "regions" / slug
    cfg, built = open_network.load(region, "tidal")
    old = original()["regions"][slug]["fixed_or_observed"]
    new = cfg["salt"].copy()
    if not precision:
        new.pop("publish_salinity_f32", None)
    upper = max(src["salinity_psu"] for k in ("rivers", "boundary") for src in new[k].values())
    left = run_case(region, store, old)
    right = run_case(region, store, new)
    assert left["geometry_sha256"] == right["geometry_sha256"]
    a, b = left["fields"], right["fields"]
    hydraulic = {}
    for name in ("times", "node_z", "end_q", "ch_level", "ch_area", "gate_q", "pool_z", "pool_q", "pool_vol"):
        if name in a or name in b:
            assert np.isfinite(a[name]).all() and np.array_equal(a[name], b[name]), name
            hydraulic[name] = int(a[name].size)
    assert np.array_equal(left["published"]["depth"], right["published"]["depth"])
    keep = a["times"] > START + 7 * DAY
    np.testing.assert_array_equal(a["times"][keep], TARGET)
    result = dict(
        geometry_sha256=left["geometry_sha256"],
        hydraulics_identical=hydraulic,
        times=len(TARGET),
        max_source=upper,
        notes=right["notes"],
        vertical_check=right["vertical"],
    )
    for name in ("ch_conc", "pool_c"):
        if name not in a:
            continue
        before, after = [nr.salinity_from_chloride(item[name][keep]) for item in (a, b)]
        assert np.isfinite(before).all() and np.isfinite(after).all()
        error = maximum(after - before * FACTOR)
        result[name] = dict(
            n=after.shape[1],
            samples=int(after.size),
            previous=summary(before),
            corrected=summary(after),
            max_scale_error=error,
        )
        assert after.min() >= -1e-8 and after.max() <= upper + 1e-6 and error <= 1e-6, result
    count = b["ch_conc"].shape[1]
    assert count == len(built["channels"])
    for label, run in (("old", left), ("new", right)):
        channels = nr.salinity_from_chloride(run["fields"]["ch_conc"][keep])
        pub = run["published"]["salinity"]
        assert pub.shape == (len(TARGET), count + len(nr._interior_passage_gates(cfg, built)))
        assert np.isfinite(pub).all() and np.isfinite(run["published"]["depth"]).all()
        error = maximum(pub[:, :count] - channels)
        result[label + "_file"] = dict(elements=pub.shape[1], samples=int(pub.size), max_channel_error=error)
        result[label + "_file"]["pass_1e_4"] = error <= 1e-4
    if precision:
        assert right["vertical"] and new["publish_salinity_f32"] is True
        expected = 2 * right["published"]["salinity"].shape[1] * np.array([95, 96, 1])
        np.testing.assert_array_equal(np.array(right["size"]) - left["size"], expected)
        result["file_checks"] = dict(
            previous_bytes=left["size"],
            corrected_bytes=right["size"],
            extra_bytes=int(expected.sum()),
            max_error_all=right["file_error"],
        )
        assert right["file_error"] <= 1.0e-4
    return result


if __name__ == "__main__":
    store = Archive(Path(sys.argv[1]))
    results = {}
    for slug in THREE:
        results[slug] = paired(slug, store)
        print(slug, results[slug], flush=True)
    passed = all(r[key]["pass_1e_4"] for r in results.values() for key in ("old_file", "new_file"))
    save(HERE / "replay.json", dict(drivers=store.summary, regions=results, passed=passed))
    print("Original publication criterion:", "pass" if passed else "fail")
