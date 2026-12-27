"""Trace the original authored values to inlet arrays and the published salinity scale."""

from pathlib import Path
import hashlib
import json
import subprocess
import tomllib
from types import SimpleNamespace

import numpy as np
from fdmr_plugins.open_network.salt import Salt
from fdmr_runner import network_run
from issued_fields import REGIONS

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "7f54b23ca960b07977ba0bc4afe02470f05f650f"
FIRST = "e0c60849c1550f180cc94c6794e9f2ee58848e97"
THREE = ("bosporus", "humboldt-bay", "mississippi-atchafalaya")


def read(path):
    return json.loads(path.read_bytes())


def save(path, data):
    if path.exists():
        assert read(path) == data
    else:
        with path.open("xb") as fp:
            fp.write((json.dumps(data, indent=2, allow_nan=False) + "\n").encode())


def materialize(raw):
    """Collect the original input tables once. Run subsequent tests from the saved receipt."""
    source = {}
    for slug in REGIONS:
        path = f"regions/{slug}/tidal.toml"
        if slug == "sf-bay-delta":
            source[slug] = dict(kind="separate")
            continue
        data = raw(BASE, path)
        config = tomllib.loads(data.decode())
        source[slug] = dict(
            sha256=hashlib.sha256(data).hexdigest(), kind="open", fixed_or_observed=config.get("salt")
        )
        if slug in THREE:
            first = tomllib.loads(raw(FIRST, path).decode())["salt"]
            source[slug]["same_as_original"] = all(
                first[k] == config["salt"][k] for k in ("boundary", "rivers")
            )
    return dict(revision=BASE, first_revision=FIRST, regions=source)


def original():
    file = HERE / "original.json"
    if file.exists():
        return read(file)

    def raw(ref, path):
        return subprocess.check_output(["git", "show", f"{ref}:{path}"], cwd=ROOT)

    records = materialize(raw)
    save(file, records)
    return records


def probe(sea, river, series=None):
    """Exercise the real boundary loader on a single channel without mixing or initial transients."""
    net = SimpleNamespace(nodes=2, channels=[(0, 1, 1000.0)], pools=[], node_ids=["river", "sea"])
    run = SimpleNamespace(t0=0, dt=300.0, steps=1, stage=[(1, [0.0, 0.0])], inflow=[(0, [1.0, 1.0])])
    d = SimpleNamespace(net=net, run=run, gates=[], notes=[])
    cfg = dict(boundary={"sea": sea}, rivers={"river": river}, dispersion_m=10.0)
    record = Salt(d, cfg, series, np.array([10000.0]), pool_volumes=[])
    return record.boundary[1], record.river_c[0], record.tr.c


def inspect(records, issued):
    assert set(records["regions"]) == set(issued["published"]) == set(REGIONS)
    check = float(network_run.salinity_from_chloride(19374))
    assert abs(check - 35.0) < 0.001
    results = {}
    for name, meta in records["regions"].items():
        inputs = meta.get("fixed_or_observed")
        cycle = issued["published"][name]
        row = dict(cycle=cycle["cycle"], status=cycle["status"])
        if inputs is not None:
            assert cycle["status"] == "sampled" and cycle["units"]["salinity"] == "psu"
            row["published"] = cycle["salinity"]
            for k in ("boundary", "rivers"):
                entries = {}
                for identifier, src in inputs[k].items():
                    if "value" in src:
                        ocean, river, initial = probe(src, src)
                        x = src["value"]
                        assert np.all(ocean == x) and np.all(river == x) and np.all(initial == x)
                        entries[identifier] = dict(
                            fixed=x,
                            solver_mg_l=float(ocean[0]),
                            equivalent_psu=float(network_run.salinity_from_chloride(x)),
                        )
                    else:
                        entries[identifier] = dict(
                            observed="chloride", source=src["source"], site=src["site"]
                        )
                row[k] = entries
        else:
            assert cycle["status"] in ("separate solver", "no salinity")
        results[name] = row
    return dict(reference_psu=check, regions=results)


if __name__ == "__main__":
    source = original()
    report = inspect(source, read(HERE / "issued.json"))
    save(HERE / "audit.json", report)
    for k, r in report["regions"].items():
        print(
            k,
            source["regions"][k].get("same_as_original"),
            r["status"],
            [round(s["equivalent_psu"], 5) for s in r.get("boundary", {}).values() if "fixed" in s],
        )
