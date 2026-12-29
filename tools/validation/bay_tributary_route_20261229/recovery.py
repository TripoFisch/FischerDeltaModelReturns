"""Support sensitivity only. Keep all original transfer scores unchanged."""

import json
import sys
from datetime import datetime, timedelta
from unittest.mock import patch

import numpy as np
from archive_rain import iso

import evaluate_route
from route_gauges import CFS, days, launch, observations
from route_inputs import CACHE, DATES, GAUGES, cdec, loc, read, save


def collect():
    info = {}
    for a, b in [
        ("2023-11-21", "2023-11-24"),
        ("2023-12-05", "2023-12-14"),
        ("2024-01-04", "2024-01-10"),
        ("2024-01-29", "2024-02-02"),
    ]:
        for tag, sensor in (("E", 20), ("D", 41)):
            name = "extra-" + a + "-" + tag
            item = cdec(GAUGES[:8], tag, a, b, name, sensor)
            info[name] = item
            print(name, item["status"], item.get("bytes"))
    save("recovery-inputs", info)


def expanded():
    raw, _ = observations("test")
    original = days(raw)
    mornings = {iso(d).date() for d in DATES["test"]}
    daily = {}
    counts = {s: 0 for s in GAUGES[:8]}
    differences = {s: [] for s in GAUGES[:8]}
    for key, item in read("recovery-inputs").items():
        for row in json.loads(loc(item).read_bytes()):
            site = row["stationId"]
            t = datetime.strptime(row["date"], "%Y-%m-%d %H:%M")
            assert row["date"] == row["obsDate"] and row["units"] == "CFS"
            if t.minute or row["value"] is None or not 0 <= row["value"] < 1e6:
                continue
            j = GAUGES.index(site)
            value = row["value"] * CFS
            if key.endswith("-D"):
                assert row["SENSOR_NUM"] == 41 and row["durCode"] == "D"
                daily[t.date(), j] = value
                continue
            assert row["SENSOR_NUM"] == 20 and row["durCode"] == "E"
            slot = raw.setdefault(t, np.full(11, np.nan))
            if not np.isfinite(slot[j]):
                if np.isfinite(original.get(t.date(), np.full(11, np.nan))[j]) or (
                    t.date() in mornings and t.hour <= 2
                ):
                    continue
                slot[j] = value
                counts[site] += 1
            else:
                differences[site].append(abs(slot[j] - value))
    return (
        raw,
        daily,
        counts,
        {
            s: {"n": len(v), "mae": float(np.mean(v)) if v else None}
            for s, v in differences.items()
        },
    )


def replay(mode, inspect):
    assert mode in ("events", "history")
    raw, backup, inserted, agreement = expanded()
    filled = {}

    def provider(day, hourly, means):
        history, current, future, stamps = launch(day, hourly, means)
        if mode == "history":
            d = iso(day).date()
            for i, j in np.argwhere(~np.isfinite(history[:, :8])):
                key = (d - timedelta(days=28 - int(i)), int(j))
                if key not in backup:
                    continue
                assert key[0] < d
                history[i, j] = backup[key]
                if i >= 14:
                    filled[day + "-" + str(i) + "-" + str(j)] = [
                        key[0].isoformat(),
                        GAUGES[j],
                    ]
        return history, current, future, stamps

    daily = days(raw)
    for date in DATES["test"]:
        h, _x, y, _age = provider(date, raw, daily)
        print(mode, date, np.isfinite(h[-14:, :8]).sum(), np.isfinite(y[:, 5:8]).sum(0))
    save(
        mode + "-coverage",
        {"inserted": inserted, "agreement": agreement, "used": filled},
    )
    if inspect:
        return

    def save_as(name, obj):
        save(mode + "-" + name, obj)

    target = CACHE / mode
    target.mkdir(exist_ok=True)
    with patch.multiple(
        evaluate_route,
        observations=lambda g: (raw, None),
        launch=provider,
        save=save_as,
        CACHE=target,
    ):
        a = evaluate_route.run("test")
        if any(k.startswith("range-") for k in a):
            evaluate_route.score("test", a)
    with np.load(CACHE / "test.npz") as base, np.load(target / "test.npz") as clone:
        unchanged = 0
        for key in base:
            m = base[key]
            ok = np.isfinite(m)
            if key == "observed":
                continue
            assert np.array_equal(clone[key][ok], m[ok]), key
            unchanged += int(ok.sum())
        print("unchanged predictions on prior support", unchanged)
    (target / "test.npz").replace(CACHE / (mode + ".npz"))
    target.rmdir()


if __name__ == "__main__":
    if sys.argv[1:] == ["collect"]:
        collect()
    else:
        for variant in ["events", "history"]:
            replay(variant, sys.argv[1:] == ["support"])
