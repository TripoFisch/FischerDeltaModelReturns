"""Reconstruct historical issue clocks and freeze the paired hours."""

import hashlib
import json
import os
from pathlib import Path

import numpy as np
from air_exchange import read
from air_response import air
from daily_weather import NEW, YEARS
from extended_heat import PARAMS, historical
from may_trial import starts, water_history
from spring_test import DAY, H, cycle, inputs, lib, load_year, predictions, sun

HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "bay_hybrid_20261228"
ROOT = Path(os.environ["RESEARCH"])
WORK = ROOT / "build" / "heatwaves"
WORK.mkdir(parents=True, exist_ok=True)
CONTROL = ("hold", "seasonal", "short", "smooth")
SEASONS = ("spring", "summer")
LEAD = np.arange(1, 337) / 24.0
# Blocks are consecutive origins. They are not independent weather events.
EPISODES = {2026: 28, 2024: 84}
THRESHOLDS = {"white": (9.0, 24.0), "green": (11.9, 21.9)}


def save(name, x):
    (HERE / name).write_text(
        json.dumps(x, indent=1, default=lambda v: v.item(), allow_nan=False) + "\n"
    )


def get(name):
    return json.loads((HERE / name).read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def temp(year, season):
    return WORK / f"{season}-{year}.npz"


def scenarios():
    for year in YEARS:
        for season in SEASONS:
            with np.load(temp(year, season)) as data:
                yield year, season, dict(data)


def scores(error):
    x = error[np.isfinite(error)]
    if not x.size:
        return None
    return {
        "n": len(x),
        "rmse": np.mean(x * x) ** 0.5,
        "mae": np.mean(abs(x)),
        "bias": x.mean(),
        "p90": np.quantile(abs(x), 0.9),
    }


def paired(p, t):
    # p covers all 24 hours at every lead, irrespective of observation outages.
    # Only the temperature-error report uses the missing-hour mask.
    n = np.isfinite(t).sum(-1)
    err = np.nansum(p - t, axis=-1) / np.maximum(1, n)
    return np.where((n >= 18) & np.isfinite(p).all(-1), err, np.nan)


def annual(y, season):
    if season == "spring":
        if y < 2026:
            names, groups, obs = water_history(y)
        else:
            names, groups, obs, _, _ = load_year(y)
        t = starts(y)
        raw = read(f"may-air-{y}.json" if y < 2026 else "spring-inputs.json")
        assert t[-1] + 14 * DAY < sun.START
        sun.START = t[0]
        sun.LAST = t[-1]
        sun.DAY0 = t[0] - 910 * DAY
        sun.ISSUES = np.array(t)
        light = sun.solar()
        stub = np.full((len(t), len(names)), np.nan)
        control = None
    else:
        names, groups, obs, control, _ = load_year(y)
        t = list(map(int, sun.ISSUES))
        raw = read(f"air-daily-{y}.json")
        extra = read(f"air-extra-{y}.json")
        for k in raw:
            assert raw[k]["source_issue"] == extra[k]["source_issue"]
            assert extra[k]["complete"]
            raw[k]["checks"].update(extra[k]["checks"])
    fits = inputs()
    table = {s: dict(v[:, :2]) for s, v in obs.items()}
    shape = (len(t), len(names))
    a = np.full((*shape, 14, 24, len(CONTROL)), np.nan)
    truth = np.full(a.shape[:-1], np.nan)
    active = np.zeros(shape, dtype=bool)
    cycles = np.full_like(truth, np.nan)
    met = np.full((len(t), 15), np.nan)
    latest = np.full(shape, np.nan)
    # Store fourteen prior daily means for delayed heat and alignment checks.
    history = np.full((*shape, 14), np.nan)
    rate = np.zeros(len(names))
    gain = np.zeros(len(names))
    for i, u in enumerate(t):
        short, long = cycle(u, raw)
        met[i] = (
            air(u, raw)
            - lib.water._basis(u + (np.arange(15) - 0.5) * DAY) @ PARAMS["air"]
        )
        past = {s: v[v[:, 0] <= u] for s, v in obs.items()}
        if control is None:
            bx, _ = predictions(past, u, i, groups, light, stub, stub.copy())
        else:
            bx = control[i].reshape(len(names), 336, 6)
        for j, s in enumerate(names):
            h = past[s][:, :2]
            detail = table[s]
            prev = np.array(
                [detail.get(r, np.nan) for r in u + np.arange(-335, 1) * H]
            ).reshape(14, 24)
            count = np.isfinite(prev).sum(-1)
            history[i, j] = np.where(
                count >= 18, np.nansum(prev, axis=-1) / np.maximum(count, 1), np.nan
            )
            b = bx[j]
            _, heat = fits[s]
            if heat:
                rate[j] = heat.retention
                gain[j] = heat.gain
            if not np.isfinite(b[0, 0]):
                continue
            latest[i, j] = h[-1, 0]
            cycles[i, j] = b[:, 2].reshape(14, 24)
            guard = not np.array_equal(b[:, 4], b[:, 5])
            active[i, j] = bool(
                heat and not guard and count[-1] >= 18 and u - h[-1, 0] <= 2 * H
            )
            kwargs = {
                "solar": b[:, 5],
                "cycles": b[:, 2],
                "suspect": guard,
                "replay": True,
            }
            q = np.column_stack(
                [b[:, 0]]
                + [
                    lib.predict(*fits[s], m, h, u, **kwargs)
                    for m in (None, short, long)
                ]
            )
            assert np.isfinite(q).all() and np.array_equal(q[:120, 2], q[:120, 3])
            if not active[i, j]:
                np.testing.assert_array_equal(q[:, 1], q[:, 3])
            a[i, j] = q.reshape(14, 24, -1)
            truth[i, j] = np.array(
                [detail.get(r, np.nan) for r in u + sun.HOURS * H]
            ).reshape(14, 24)
    assert np.isfinite(met).all()
    idx = {k: [names.index(s) for s in v] for k, v in groups.items()}
    e = np.stack([paired(a[..., j], truth) for j in range(len(CONTROL))], -1)
    if season == "spring":
        if y < 2026:
            with np.load(BASE / f"may-predictions-{y}.npz") as z:
                assert z["names"].tolist() == names and z["starts"].tolist() == t
                expected = z["residual"][..., :4]
        else:
            ss = read("spring-thermal.json")
            assert ss["names"] == names and ss["starts"] == t
            expected = np.array(ss["errors"], float)
    else:
        with np.load(BASE / f"buffer-{y}.npz") as z:
            assert z["names"].tolist() == names and z["starts"].tolist() == t
            expected = z["scores"][..., :3]
    actual = e[..., -expected.shape[-1] :]
    np.testing.assert_allclose(expected, actual, atol=1e-9, rtol=0, equal_nan=True)
    assert np.array_equal(
        np.isfinite(e), np.broadcast_to(np.isfinite(e[..., 0:1]), e.shape)
    )
    replicated = np.nanmax(abs(expected - actual))
    np.savez_compressed(
        temp(y, season),
        ref=a,
        cycles=cycles,
        truth=truth,
        error=e,
        met=met,
        names=names,
        clock=t,
        latest=latest,
        active=active,
        air_r=historical(),
        history=history,
        alpha=rate,
        gain=gain,
        new=np.isin(t, NEW),
        **idx,
    )
    panels = {}
    for k, ix in idx.items():
        ar = e[:, ix]
        n = np.isfinite(truth[:, ix]).sum(-1)
        ok = np.isfinite(ar[..., 0])
        metrics = {m: scores(ar[..., j]) for j, m in enumerate(CONTROL)}
        episodes = {}
        if season == "summer" and y in EPISODES:
            block = slice(EPISODES[y], EPISODES[y] + 14)
            episodes = {m: scores(ar[block, ..., j]) for j, m in enumerate(CONTROL)}
        panels[k] = {
            "days": ok.sum(),
            "scheduled": ok.size,
            "partial": np.sum((n < 24) & ok),
            "excluded": np.sum(n < 18),
            "summary": metrics,
            "episodes": episodes,
            "per_site": {names[j]: scores(e[:, j, :, 3]) for j in ix},
        }
    return {
        "maximum": replicated,
        "names": names,
        "active": active.sum(),
        "possible": active.size,
        "starts": len(t),
        "groups": panels,
    }


def main():
    out = {}
    for y in YEARS:
        for season in SEASONS:
            panel = out[f"{y}-{season}"] = annual(y, season)
            print(
                y,
                season,
                panel["maximum"],
                [g["days"] for g in panel["groups"].values()],
                flush=True,
            )
    for season, total in (("spring", 10154), ("summer", 66672)):
        assert (
            sum(
                v["days"]
                for k, x in out.items()
                if k.endswith(season)
                for v in x["groups"].values()
            )
            == total
        )
    save("archive.json", out)


if __name__ == "__main__":
    main()
