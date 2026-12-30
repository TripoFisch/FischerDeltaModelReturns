"""Apply sky treatments to the frozen weather method without using later observations."""

from pathlib import Path
import hashlib
import json
import sys
import numpy as np

from forcing import inputs, weather, PIN, digest
from local_cycles import revise
from trace_heat import SITES, load, oq, STEP
from fdmr_plugins.river_routing import heat

HERE = Path(__file__).resolve().parent
CONTROL = HERE.parent / "delta_water_tags_20261230" / "paths.json"
CLOUD = ("L", "both", "sun", "sky")


def prepare(key, work, archive):
    case = load(key, work, archive / "season" / "09-18")
    ref, water, _, data, _, _, _, clock = case
    earlier = json.loads(CONTROL.read_bytes())["issues"][key]["meta"]
    assert water == earlier["water"] and data["issue"] == earlier["issue"]
    driver = archive / ("sky_extra" if key == "09-18" else "sky") / "driver.json"
    assert digest(driver) == earlier["driver_sha256"]
    if key != "09-18":
        assert digest(driver) == PIN
    sky = json.loads(driver.read_bytes())[key]
    assert sky["cycle"] == earlier["cycle"] < sky["origin"]
    whole, horizon = weather(data, sky)
    assert horizon == earlier["full_h"] * 3600
    packet, _ = revise(whole, data, sky, "L")
    assert np.all(np.diff(clock) == 300)
    report = {
        k: earlier[k]
        for k in ("water", "issue", "cycle", "full_h", "supported_h", "driver_sha256")
    }
    report["ledger"] = {}
    return case, packet, earlier, report


def moments(data, clock):
    cut = (data["issue"] - data["start"]) // STEP + 1
    before = np.array(data["weather"]["cloud_cover"][cut - 7 * 96 : cut]).reshape(7, 96)
    assert before.min() >= 0 and before.max() <= 1
    later = clock > data["issue"]
    offset = clock[later] - data["issue"]
    at = np.arange(0, offset[-1] + STEP, STEP)
    daily = np.array(
        [
            np.interp(offset, at, np.r_[before[-1, -1], np.resize(day, len(at) - 1)])
            for day in before
        ]
    )
    return daily.mean(axis=0), (daily * daily).mean(axis=0)


def apply_moments(surface, data, clock, name, run_end):
    mean, square = moments(data, clock)
    later = clock > data["issue"]
    np.testing.assert_allclose(surface.cloud[later], mean, rtol=0.0, atol=1.0e-12)
    excess = square - mean**2
    assert excess.min() >= -1.0e-12
    rad = surface.sun[later]
    stronger = rad * (1.0 - 0.65 * square) / (1.0 - 0.65 * mean**2)
    assert np.max(stronger - rad) < 1.0e-8
    thermal = (
        heat.SIGMA
        * (surface.air[later] + 273.15) ** 4
        * (1 - heat.LONGWAVE_REFLECTED)
        * (heat.BRUNT_A + heat.BRUNT_B * np.sqrt(heat.vapour_mmhg(surface.dew[later])))
        * heat.CLOUD_LONGWAVE
        * excess
    )
    assert np.min(thermal) > -1.0e-8
    valid = clock[later] <= run_end
    diag = dict(
        variance=float(excess[valid].mean()),
        short_change=0.0
        if name == "sky"
        else float(((1.0 - heat.ALBEDO) * (stronger - rad))[valid].mean()),
        long_change=0.0 if name == "sun" else float(thermal[valid].mean()),
    )
    for side in (surface, surface.other):
        if name in ("sun", "both"):
            side.sun[later] = stronger
        if name in ("sky", "both"):
            side.cloud[later] = np.sqrt(square)
    return diag


def simulate(key, work, archive, out, methods=CLOUD, alter=apply_moments):
    case, packet, previous, report = prepare(key, work, archive)
    _, _, cfg, data, g, w, geom, clock = case
    times = clock[clock % STEP == 0]
    after = times > data["issue"]
    sites = {r["site"]: g.channel_ids.index(r["channel"]) for r in cfg["temp_checks"]}
    columns = [sites[s] for s in SITES]
    with np.load(archive / "switch" / (key + ".npz")) as old:
        np.testing.assert_array_equal(old["times"], times[after])
        np.testing.assert_array_equal(old["sites"], SITES)
        values = {k: old[k] for k in ("base", "L")}
    stop = data["issue"] + previous["supported_h"] * 3600
    for name in methods:
        src, t0, air = inputs(case, packet, "C")
        diag = {} if name == "L" else alter(air, data, clock, name, stop)
        layer, budget = oq.carry(
            "temperature", g, w, times, geom, (src, t0, air), first=1
        )
        assert budget["relative_error"] < 1.0e-7
        sha = hashlib.sha256(layer.channels.astype("<f4").tobytes()).hexdigest()
        if name == "L":
            assert sha == previous["ledger"]["L"]["digest"]
            np.testing.assert_array_equal(
                layer.channels[after][:, columns], values["L"]
            )
            warm = layer.channels[~after].copy()
        else:
            np.testing.assert_array_equal(warm, layer.channels[~after])
            values[name] = layer.channels[after][:, columns]
        report["ledger"][name] = dict(budget=budget, digest=sha, flux=diag)
        print(key, name, sha[:12], flush=True)
    np.savez(out / (key + ".npz"), times=times[after], sites=SITES, **values)
    (out / (key + ".json")).write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    simulate(sys.argv[1], *map(Path, sys.argv[2:]))
