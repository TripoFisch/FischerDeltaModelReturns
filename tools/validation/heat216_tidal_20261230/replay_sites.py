"""Capture source-free thermometer outputs from the frozen direct heat calculation."""

import json
import multiprocessing as mp
import os
from pathlib import Path
from unittest.mock import patch

import numpy as np
from records import PRIOR, ROOT, load
from run_weather import KEYS, cross, digest, oq

SOURCE = load(ROOT / "newwater.json")["locations"]
FRESH = {
    s: r
    for s, r in SOURCE.items()
    if any(t["usable"] for t in r.get("starts", {}).values())
}
EARLY = load(ROOT.parent / "heat216_residence_20261230/pondchannels.json")["details"]
LAYOUT = {
    **FRESH,
    **{f"cdec:{s}": v for s, v in EARLY.items() if v["original"] or v["eligible"]},
}
WEATHER = load(PRIOR / "skyspan.json")["issues"]
PREVIOUS = load(PRIOR / "shortweather.json")["issues"]


def moves(flow, at, ids):
    # A solver flow is a five-minute interval mean ending at the timestep.
    # Accumulate the preceding three, then preserve the two ends separately.
    return np.mean([flow[np.ix_(at - j, ids)] for j in range(3)], axis=0).astype(float)


def run(day):
    archive = Path(os.environ["X"])
    path = Path(os.environ["U"]) / "extended"
    old = Path(os.environ["WX"]) / "forcing" / "all"
    clock = WEATHER[day]
    issue = clock["issue"]
    source = PREVIOUS[day]["meta"]["modes"]["channel"]
    assert source["issue"] == issue
    assert digest(old / (day + "-all.npz")) == source["columns"]
    assert digest(old / (day + "-C.npz")) == source["thermal"]
    with np.load(old / (day + "-all.npz")) as proof:
        control = proof["temperatures"].copy()
        stamps = proof["times"].copy()
    storage = {}
    receipt = {
        "issue": issue,
        "water": source["water"],
        "weather": source["driver"],
        "cycle": source["cycle"],
    }
    raw = cross.inputs
    rows = []
    cells = []

    def configure(case, packet, branch):
        _, water, cfg, _, g, w, geom, all_times = case
        assert (
            issue == packet["issue"]
            and branch == "C"
            and water == source["water"]
            and g.dt == 300
        )
        assert not (
            {q["site"] for q in cfg["temp_checks"]} & {s.split(":")[1] for s in FRESH}
        )
        src, start, air = raw(case, packet, branch)
        channel_ids = [d["channel"] for d in LAYOUT.values()]
        indices = np.array([g.channel_ids.index(code) for code in channel_ids])
        assert len(set(channel_ids)) == len(channel_ids)
        legacy = [g.channel_ids.index(d["channel"]) for d in EARLY.values()]
        valid = np.flatnonzero((all_times > issue) & (all_times % 900 == 0))
        np.testing.assert_array_equal(all_times[valid], stamps)
        earlier = issue + 900 * np.arange(-671, 1)
        prior = np.searchsorted(all_times, earlier)
        np.testing.assert_array_equal(all_times[prior], earlier)
        assert prior[0] >= 3
        selected = np.r_[prior, valid]
        volume = w.volume[np.ix_(selected, indices)]
        area = geom.surface[np.ix_(selected, indices)]
        distances = g.net.length[indices]
        assert min(volume.min(), area.min(), distances.min()) > 0
        views = []
        for name, m in LAYOUT.items():
            provider, site = name.split(":")
            feet = (
                m["hydraulic_m"] / 0.3048 if name in FRESH else m["position_m"] / 0.3048
            )
            views.append(
                {
                    "source": provider,
                    "site": site,
                    "distance": feet,
                    "channel": m["channel"],
                    "parameter": "water_temperature",
                }
            )
        sensors, missing = oq.sensors(g, views, stamps, np.nan)
        assert not missing and len(sensors) == len(views), missing
        first = np.array([v.left for v in sensors])
        second = np.array([v.right for v in sensors])
        weight = np.array([v.weight for v in sensors])
        flow = moves(w.flow, selected, indices)
        storage.update(
            times=stamps,
            history=earlier,
            volume=volume,
            area=area,
            flow=flow,
            length=distances,
            sun=air.sun[selected],
            ids=channel_ids,
            names=list(LAYOUT),
        )
        receipt.update(
            ids=channel_ids,
            names=list(LAYOUT),
            cells=g.net.n[indices].tolist(),
            distances_m=distances.tolist(),
        )
        previous = air.step

        def capture(i, tr, sections, flow, dt):
            previous(i, tr, sections, flow, dt)
            if all_times[i] <= issue or all_times[i] % 900:
                return
            assert i == valid[len(rows)]
            y = np.bincount(g.net.channel_of, tr.v * tr.c) / np.bincount(
                g.net.channel_of, tr.v
            )
            projected = y.astype(np.float32)
            np.testing.assert_array_equal(projected[legacy], control[len(rows)])
            rows.append(projected[indices])
            cells.append(tr.c[first] + weight * (tr.c[second] - tr.c[first]))

        air.step = capture
        storage["air"] = air
        storage["valid"] = valid
        return src, start, air

    with patch.object(cross, "inputs", configure):
        cross.run(
            (day, ("C",), Path(os.environ["W"]), archive, Path(os.environ["REF"]), path)
        )
    assert len(rows) == len(stamps)
    saved = path / (day + "-C.npz")
    assert digest(saved) == source["thermal"]
    heat = load(saved.with_suffix(".json"))["budget"]
    assert heat["relative_error"] < 1e-7
    receipt.update(
        thermal=digest(saved),
        relative_error=heat["relative_error"],
        unchanged=source["columns"],
    )
    air = storage.pop("air")
    steps = storage.pop("valid")
    for key, array in (("channel", rows), ("section", cells)):
        series = np.array(array).astype(float)
        assert np.isfinite(series).all() and series.min() >= -2 and series.max() <= 45
        storage[key] = series
        storage[key + "_flux"] = np.array(
            [air.flux(i, y) for i, y in zip(steps, series, strict=True)]
        )
        storage[key + "_loss"] = np.array(
            [
                (air.flux(i, y - 0.1) - air.flux(i, y + 0.1)) / 0.2
                for i, y in zip(steps, series, strict=True)
            ]
        )
    receipt["quarters"] = len(stamps)
    file = path / (day + "-targets.npz")
    np.savez(file, **storage)
    receipt["extended"] = digest(file)
    (path / (day + "-receipt.json")).write_text(
        json.dumps(receipt, allow_nan=False) + "\n"
    )
    print(day, "full history and channel identity verified", flush=True)


if __name__ == "__main__":
    path = Path(os.environ["U"]) / "extended"
    path.mkdir(exist_ok=True)
    with mp.get_context("spawn").Pool(3) as workers:
        list(workers.imap_unordered(run, KEYS, chunksize=1))
