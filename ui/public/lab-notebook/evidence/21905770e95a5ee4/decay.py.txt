"""Time-limited earlier temperature analogues, assessed only as point forecasts."""

import json
from pathlib import Path
import sys
import numpy as np
from analog import archive, days_of, predict
from support import earlier, HERE, KEYS, SITES, TARGETS, load, output
from tails import point
import bands

CANDIDATES = ("gate", "sine", "decay")


def envelopes(h):
    return dict(
        gate=((h > 24) & (h <= 168)).astype(float),
        sine=np.sin(np.pi * np.clip((h - 24.0) / 144.0, 0.0, 1.0))
        * ((h > 24) & (h < 168)),
        decay=-np.expm1(-h / 25.0) * np.exp(-h / 168.0),
    )


def correction(train, r):
    a = predict(archive(train), r["future"])
    return np.array([v["transition"][0][1] for v in a])[days_of(r)]


def daily(calls):
    names = list(calls[0]["point"])
    days = {s: [] for s in SITES}
    for r in calls:
        diff = np.column_stack([r["point"][k] for k in names])
        for _, _, _, z in bands.daily(r["elapsed"], diff):
            days[r["site"]].append(z)
    value = np.mean(
        [np.sqrt(np.mean(np.array(v) ** 2, axis=0)) for v in days.values()], axis=0
    )
    return dict(
        n=sum(map(len, days.values())), rmse=dict(zip(names, value, strict=True))
    )


def dropped(pairs, omit):
    data = []
    for key in TARGETS:
        if key == omit:
            continue
        data.append(
            np.mean(
                [
                    v["rmse"]
                    for label, v in pairs.items()
                    if label.startswith(key) and label.split()[1] != omit
                ]
            )
        )
    return np.mean(data)


def run(rows):
    calls = []
    for r in rows:
        if r["key"] not in TARGETS:
            continue
        prior = earlier(rows, r)
        elapsed = r["time"] - r["origin"]
        v = dict(r["residual"])
        m = correction(prior, r)
        v["transition"] = v["previous"] - m
        for k, w in envelopes(elapsed / 3600.0).items():
            v[k] = v["previous"] - w * m
        calls.append(
            dict(key=r["key"], site=r["site"], band=r["band"], elapsed=elapsed, point=v)
        )
    out = point(calls)
    out["daily"] = daily(calls)
    old = json.loads((HERE / "analog.json").read_bytes())["point"]["scores"]
    for label in old:
        for k in ("previous", "transition", "hold", "base"):
            assert old[label][k] == out["scores"][label][k]
    main = out["scores"]["all"]
    for k in CANDIDATES:
        v = out["checks"][k]
        wins = [
            d
            for d in TARGETS
            if all(
                main[k]["starts"][d][f] < main["previous"]["starts"][d][f]
                for f in ("mae", "rmse")
            )
        ]
        v["wins"] = wins
        v["passes"] = bool(
            v["passes"]
            and len(wins) >= 3
            and out["daily"]["rmse"][k] <= out["daily"]["rmse"]["previous"]
        )
        v["drop_delta"] = {
            d: dropped(main[k]["pairs"], d) - dropped(main["previous"]["pairs"], d)
            for d in (*SITES, *TARGETS)
        }
    influence = {}
    for key in TARGETS:
        cases = [r for r in rows if r["key"] == key and r["band"] == "two_seven"]
        by = {}
        for drop in KEYS[: KEYS.index(key)]:
            errors = []
            for r in cases:
                prior = [p for p in earlier(rows, r) if p["key"] != drop]
                assert len(set(p["key"] for p in prior)) >= 2
                diff = r["residual"]["previous"] - correction(prior, r)
                errors.append(np.sqrt(np.mean(diff**2)))
            by[drop] = np.mean(errors)
        influence[key] = by
    out["omitted_prior"] = influence
    return out


if __name__ == "__main__":
    output(run(load(*map(Path, sys.argv[1:]))))
