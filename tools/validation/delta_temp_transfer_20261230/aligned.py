"""Compare simultaneous and displaced forecast joins with the same surface law."""

from pathlib import Path
import sys
import hashlib
import json
from unittest.mock import patch
import numpy as np

import judge
from sky import prepare
from memory import pass_water
from clock_scores import DT, HOUR, KEYS, SITES, digest
from forcing import inputs, weather, oq
from local_cycles import revise

ARMS = ("L", "aligned", "offset", "surface")
RECEIPT = (
    Path(__file__).resolve().parent.parent
    / "delta_marine_air_20261230"
    / "sources.json"
)


def trajectory(at, marks, raw, instant, last, bridge=True):
    assert 0 < marks[0] <= 3 * HOUR and np.all(np.diff(marks) == 3 * HOUR)
    assert np.all(at >= 0.0)
    if bridge:
        line = np.interp(at, np.r_[0, marks], np.r_[instant, raw])
    else:
        line = np.interp(at, marks, raw)
    return line + (last - instant) * np.maximum(1.0 - at / (24 * HOUR), 0.0)


def change(packet, control, driver, instant, bridge):
    raw, _ = weather(packet, driver)
    air = raw["weather"]["air_temperature"]
    origin = packet["issue"]
    cut = (origin - packet["start"]) // DT
    elapsed = DT * np.arange(1, len(air) - cut)
    times = np.array([p["t"] - origin for p in driver["points"]])
    native = np.array([p["air_temperature"] for p in driver["points"]])
    corrected = trajectory(elapsed, times, native, instant, air[cut], bridge)
    air[cut + 1 :] = corrected.tolist()
    updated, meta = revise(raw, packet, driver, "L")
    for field, row in updated["weather"].items():
        old = control["weather"][field]
        assert row[: cut + 1] == old[: cut + 1] and row[cut + 96 :] == old[cut + 96 :]
        if field not in ("air_temperature", "dew_point"):
            assert row == old
    meta.update(
        first_shift_C=float(
            corrected[0] - control["weather"]["air_temperature"][cut + 1]
        ),
        mean_shift_C=float(
            np.mean(
                corrected[:96]
                - control["weather"]["air_temperature"][cut + 1 : cut + 97]
            )
        ),
    )
    return updated, meta


def run(key, work, root, out):
    assert key in KEYS
    case, control, ref, logs = prepare(key, work, root)
    _, _, cfg, data, g, w, geom, clock = case
    sky = json.loads(
        (root / ("sky_extra" if key == "09-18" else "sky") / "driver.json").read_bytes()
    )[key]
    driver = root / "marineair" / (key + "-gfs.json")
    assert digest(driver) == json.loads(RECEIPT.read_bytes())[key]["raw_digest"]
    raw = np.asarray(
        json.loads(driver.read_bytes())[0]["hourly"]["temperature_2m"], dtype=float
    )
    marks = np.array([p["t"] - sky["cycle"] for p in sky["points"]])
    assert np.all(marks % HOUR == 0) and marks[0] == 9 * HOUR
    np.testing.assert_array_equal(
        raw[marks // HOUR], [p["air_temperature"] for p in sky["points"]]
    )
    age = (data["issue"] - sky["cycle"]) / HOUR
    assert age in (6, 8)
    aligned = float(np.interp(age, [6, 9], raw[[6, 9]]))
    where = int(np.searchsorted(clock, data["issue"]))
    assert clock[where] == data["issue"]
    history, _, receipt = pass_water(case, 1, where)
    assert receipt["relative_error"] < 1e-7
    logs["age"] = age
    logs["ledger"]["L"] = ref["ledger"]["L"]
    times = clock[clock % DT == 0]
    after = times > data["issue"]
    lookup = {s["site"]: g.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    cols = [lookup[s] for s in SITES]
    with np.load(root / "switch" / (key + ".npz")) as f:
        np.testing.assert_array_equal(f["times"], times[after])
        assert tuple(f["sites"]) == tuple(SITES)
        values = {m: f[m] for m in ("base", "L")}
    original, initial, _ = inputs(case, control, "C")
    for arm in ARMS[1:]:
        p, info = change(data, control, sky, aligned, arm != "offset")
        source, temp, surface = inputs(case, p, "C")
        assert initial == temp
        if arm == "surface":
            source = original
        for n, a in source.conc.items():
            np.testing.assert_array_equal(a[: where + 1], original.conc[n][: where + 1])
        for n, a in source.boundary.items():
            np.testing.assert_array_equal(a, original.boundary[n])
        layer, budget = oq.carry(
            "temperature", g, w, times, geom, (source, temp, surface), first=1
        )
        v = layer.channels
        assert budget["relative_error"] < 1e-7 and -2 <= v.min() and v.max() <= 45
        np.testing.assert_array_equal(v[~after], history)
        values[arm] = v[after][:, cols]
        logs["ledger"][arm] = dict(
            digest=hashlib.sha256(v.astype("<f4").tobytes()).hexdigest(),
            limits=info,
            budget=budget,
            low=float(v.min()),
            high=float(v.max()),
        )
        print(key, arm, flush=True)
    np.savez(out / (key + ".npz"), times=times[after], sites=SITES, **values)
    (out / (key + ".json")).write_text(json.dumps(logs, allow_nan=False))


def score(out, archive):
    with patch.dict(judge.ARMS, {"aligned": ARMS}):
        data = judge.verify("aligned", out, archive, KEYS)
    for checks in data["checks"].values():
        checks["passes_clock"] = bool(
            checks["L"]["passed"]
            and checks["L"]["lead"]["day_1"] < 1
            and max(
                max(checks["base"]["site"].values()),
                max(checks["base"]["lead"].values()),
                checks["base"]["september_rvb"],
            )
            <= 1.05
        )
    return data


if __name__ == "__main__":
    if sys.argv[1] == "verify":
        print(json.dumps(score(*map(Path, sys.argv[2:])), indent=2, allow_nan=False))
    else:
        run(sys.argv[1], *map(Path, sys.argv[2:]))
