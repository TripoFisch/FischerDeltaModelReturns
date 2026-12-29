"""Re-use only the locked hourly predictions and already studied weather fields."""

import json
import os
import sys
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch

import collect_spawn
import numpy as np
from prepare_spawn import SITES, sample, times

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BIO = HERE.parent / "bay_spawn_exposure_20261229"
TS = HERE.parent / "bay_thermal_source_20261229"
HY = HERE.parent / "bay_hybrid_20261228"
YEARS = (2023, 2024, 2026)
PLANS = {
    "baseline-plan.md": "1dc95347d5be7baa94321776d59e2ed4835bc832fde6e442be367746f3bd09b2",
    "chinook-plan.md": "d6749e604e18a7dd247d95636a6b8379767aa042e8308c485823c244cf67571d",
    "coverage-plan.md": "d64c49e5b379f3e797770966f2b318c63682699900a45237c945586b2f78044a",
    "forcing-plan.md": "b7d8bbd015d8943290b71286b04a380c1194ee795e39f0f7fd669c0a1a76ab74",
    "phase-plan.md": "a2beb645f0e90807f39f8901ee8ee9f481d544640c46c81e034b1df32a619673",
    "pulse-plan.md": "f3df8b856bd95a1cf55e87a90644dc11d360784fc4502404309a5c91fa6b3306",
    "selection-plan.md": "817be13e2e6ccefa6870daed9209f7e39ea6392619cec967d0bfb2c7a1faa3d6",
    "sensors-plan.md": "844e5e9087c976434869ff8bb296ca903f3a21f407022a31add21dd683f703e0",
    "uncertainty-plan.md": "c6131c29eb5aa6d913ec67cada2ffae8c989d871e4dd26a86dd18db92405dd46",
}


def digest(p):
    return sha256(p.read_bytes()).hexdigest()


def read(k, folder=HERE):
    return json.loads((folder / (k + ".json")).read_bytes())


def save(k, data):
    (HERE / (k + ".json")).write_text(
        json.dumps(data, indent=1, allow_nan=False, default=lambda a: a.tolist()) + "\n"
    )


def deps():
    files = [p / "receipts.json" for p in (TS, BIO)]
    files.extend(
        TS / (k + ".py") for k in ("source_hours", "forcing_source", "collect_source")
    )
    files.extend(
        BIO / (k + ".py") for k in ("prepare_spawn", "spawn_inputs", "collect_spawn")
    )
    files.append(BIO / "identity.json")
    for y in YEARS:
        files.append(BIO / f"riffle-{y}.json")
        files.extend(
            [
                HY / f"air-daily-{y}.json",
                HY / f"air-extra-{y}.json",
                HY / ("spring-inputs.json" if y == 2026 else f"may-air-{y}.json"),
            ]
        )
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(files)}


def inputs():
    archive = read("receipts", BIO)
    water = read("receipts", TS)
    paths = {}
    for y in YEARS:
        forecast = f"paths-{y}.npz"
        measured = f"water-{y}.npz"
        riffle = read(f"riffle-{y}", BIO)["H"]
        paths.update(
            {
                "BIOCACHE/" + forecast: archive["forecasts"][forecast],
                "TS/" + measured: water["separate"][measured],
                "BIOCACHE/" + riffle["cache"]: riffle["sha256"],
            }
        )
    for path, h in paths.items():
        key, name = path.split("/")
        assert Path(name).name == name
        assert digest(Path(os.environ[key]) / name) == h, path
    return paths


def protocol():
    return {
        "dependencies": deps(),
        "inputs": inputs(),
        "host_plans": PLANS,
        "sites": SITES,
        "issues": {str(y): times(y).tolist() for y in YEARS},
    }


def snapshot(k):
    assert not (HERE / (k + ".json")).exists()
    files = {p.name: digest(p) for p in sorted(HERE.iterdir()) if p.is_file()}
    save(k, {"files": files, **protocol()})


def check(k):
    d = read(k)
    assert d == d | protocol()
    for name, h in d["files"].items():
        assert digest(HERE / name) == h, name


def prepare(y, case="main"):
    assert y in YEARS
    cache = Path(os.environ["BIOCACHE"])
    with patch.object(collect_spawn, "CACHE", cache):
        x, z = sample(y, case)
    with np.load(cache / f"paths-{y}.npz", allow_pickle=False) as a:
        np.testing.assert_array_equal(x["time"], a["time"])
        if case == "main":
            for k in ("hourly", "ready", "clean"):
                np.testing.assert_array_equal(z[k], a[k])
        forecasts = {
            k: a[k]
            for k in (
                "hour_raw",
                "hour_cycle_branch_blend",
                "hour_harmonic",
                "t_branch_blend",
                "flow_prior",
                "ready",
            )
        }
    return x, z, forecasts


if __name__ == "__main__":
    if sys.argv[1:] == ["pre"]:
        snapshot("pre")
    elif sys.argv[1:] == ["end"]:
        check("pre")
        snapshot("evaluated")
    elif sys.argv[1:] == ["check"]:
        check("pre")
    else:
        raise RuntimeError("pre, end or check")
