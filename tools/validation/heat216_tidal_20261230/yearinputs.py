"""Recreate the historical GEFS-driven point control for the open year alone."""

import json
import os
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from heat_climate import background
from season import (
    NAMES,
    ROLE,
    SOURCE,
    fingerprint,
    load,
    plateau,
    repair,
    set_year,
    sun,
)

ROOT = Path(__file__).resolve().parent
OUTPUT = Path(os.environ["U"])
PRIOR = ROOT.parent / "heat216_margin_20261230"
BASE = Path(os.environ["T"])
DAY = 86400
H = 3600
LEADS = tuple(24 * d + h for d in range(15) for h in (6, 12, 18))
MET = load(SOURCE / "air-weights.json")
NORMAL = load(SOURCE / "climate-coefficients.json")
WEIGHTS = {s: float(v["memory"]) for s, v in MET["sites"].items()}
CURRENT = ("confidence", "short", "direct")
EXPECTED = ("seasonal", "short", "direct")


def verified(origin, pack):
    key = datetime.fromtimestamp(origin, UTC).strftime("%Y%m%d")
    issue = origin - 20 * H
    when = datetime.fromtimestamp(issue, UTC)
    fields = {}
    latest = 0
    timely = 0
    for r in pack.values():
        a = r[key]
        assert a["source_issue"] == issue and a["start"] == origin and a["complete"]
        for lead, v in a["checks"].items():
            h = int(lead)
            assert h in LEADS and h not in fields and v["lead"] == h
            assert v["status"] == "supported"
            url = f"https://noaa-gefs-pds.s3.amazonaws.com/gefs.{when:%Y%m%d/%H}/atmos/pgrb2ap5/gec00.t{when:%H}z.pgrb2a.0p50.f{h:03}"
            assert v["url"] == url and -60 < v["air"] < 65
            assert 0 <= v["range"][0] < v["range"][1]
            for label in ("index", "field"):
                receipt = v[label]
                assert issue <= receipt["modified"] <= origin
                assert len(bytes.fromhex(receipt["sha256"])) == 32
                latest = max(latest, receipt["modified"])
                timely += int(receipt["retrieved"] <= origin)
            fields[h] = v["air"]
    assert len(fields) == 45 and tuple(sorted(fields)) == LEADS
    temperatures = np.array([fields[h] for h in LEADS]).reshape(15, 3)
    return temperatures, {
        "start": origin,
        "cycle": issue,
        "latest_modified": latest,
        "verified_entries": len(fields) * 2,
        "receipts_by_issue": timely,
    }


def climate(t, s, a, F, confidence, air):
    # The seasonal baseline and solar guards are fixed before this test.
    cfg = NORMAL[s]
    result = {"short": confidence, "direct": confidence}
    guard = F[:, 4]
    good = plateau(a, t)
    if good is not None and np.sum(good[:, 0] > good[-1, 0] - DAY) >= 18:
        guard = repair(good, t, F, None)[:, 1]
    prior = a[a[:, 0] > t - DAY]
    if s not in WEIGHTS or len(prior) < 18 or not np.array_equal(guard, F[:, 4]):
        return result, False, guard
    assert "wave" in cfg
    rate = WEIGHTS[s]
    gain = MET["sites"][s]["gain"]
    old = prior[-1, 0]
    start, station, *later = background(
        np.r_[t - DAY / 2, old, t + sun.HOURS * H]
    ) @ np.array(cfg["wave"])
    change = (
        np.array(later)
        - station
        + (prior[:, 1].mean() - start)
        * (rate ** ((t - old) / DAY + sun.HOURS / 24.0) - 1.0)
    )
    weather = air.mean(axis=1)
    noise = weather - background(t + np.arange(15) * DAY - DAY / 2) @ MET["air"]
    store = np.zeros(15)
    for d in range(1, 15):
        store[d] = rate * store[d - 1] + (gain * noise[d] if d <= 5 else 0.0)
    proposal = F[:, 2] + change + np.interp(sun.HOURS, np.arange(15) * 24, store)
    decay = 0.5 * rate ** (sun.HOURS / 24.0)
    result["short"] = confidence + decay * (proposal - confidence)
    extra = np.zeros(15)
    for d in range(6, 15):
        extra[d] = rate * extra[d - 1] + gain * noise[d]
    result["direct"] = result["short"] + decay * np.interp(
        sun.HOURS, np.arange(15) * 24, extra
    )
    return result, True, guard


def daily_errors(truth, sample):
    obs = truth.reshape(142, 12, 14, 24)
    err = sample.reshape(obs.shape) - obs
    n = np.isfinite(obs).sum(axis=-1)
    assert np.all((n == 0) | (n >= 18))
    return np.where(n > 0, np.nansum(err, axis=-1) / np.maximum(n, 1), np.nan)


def build():
    set_year(2024)
    prior = load(BASE / "season.json")
    oldfile = BASE / "historical.npz"
    assert prior["array"] == fingerprint(oldfile)
    assert prior["groups"] == ROLE
    assert prior["inputs"]["weather-2024.npz"] == fingerprint(
        SOURCE / "weather-2024.npz"
    )
    with np.load(oldfile) as rows:
        x = {
            k: rows[k]
            for k in ("times", "hold", "enabled", "guard", "confidence", "truth")
        }
    with np.load(SOURCE / "weather-2024.npz") as rows:
        observed = {s: rows[s] for s in NAMES}
    np.testing.assert_array_equal(x["times"], sun.ISSUES)
    assert len(sun.ISSUES) == 142
    controls = load(SOURCE / "extra-values-2024.json")
    assert controls["sites"] == NAMES and controls["t"] == x["times"].tolist()
    source = {
        label: load(SOURCE / f"air-{label}-2024.json") for label in ("daily", "extra")
    }
    files = [
        "air-daily-2024.json",
        "air-extra-2024.json",
        "extra-values-2024.json",
        "air-weights.json",
        "climate-coefficients.json",
        "weather-2024.npz",
    ]
    rec = {
        "files": {s: fingerprint(SOURCE / s) for s in files},
        "original": prior["array"],
        "clocks": [],
        "groups": ROLE,
        "methods": {},
    }
    short = np.full_like(x["confidence"], np.nan)
    direct = short.copy()
    allowed = np.zeros(short.shape[:2], bool)
    sky = np.zeros((142, 15, 3))
    history = np.full((142, 12, 168), np.nan)
    curve = sun.solar()
    for i, t in enumerate(map(int, x["times"])):
        met, note = verified(t, source)
        rec["clocks"].append(note)
        sky[i] = met
        paths = {s: a[a[:, 0] <= t] for s, a in observed.items()}
        fitted = {s: sun.coefficients(paths[s], t, curve) for s in ROLE["interior"]}
        for j, s in enumerate(NAMES):
            a = paths[s]
            F = sun.predict(a, t, s, fitted)
            if F is None:
                assert not np.isfinite(x["confidence"][i, j]).any()
                continue
            assert a[-1, 0] <= t
            seen = a[a[:, 0] > t - 7 * DAY]
            ix = ((seen[:, 0] - t) / H).astype(int) + 167
            assert len(set(ix)) == len(ix) and np.all(t + H * (ix - 167) == seen[:, 0])
            history[i, j, ix] = seen[:, 1]
            out, on, guard = climate(t, s, a, F, x["confidence"][i, j], met)
            np.testing.assert_allclose(guard, x["guard"][i, j], rtol=0, atol=1e-10)
            np.testing.assert_array_equal(F[:, 0], x["hold"][i, j])
            short[i, j] = out["short"]
            direct[i, j] = out["direct"]
            allowed[i, j] = on
    x.update(short=short, direct=direct, active=allowed, sky=sky, history=history)
    frozen = np.array(controls["errors"], float)
    for key, earlier in zip(CURRENT, EXPECTED, strict=True):
        d = daily_errors(x["truth"], x[key])
        ref = frozen[..., controls["methods"].index(earlier)]
        np.testing.assert_allclose(d, ref, atol=1e-8, equal_nan=True, rtol=0)
        rec["methods"][key] = {
            "pairs": int(np.isfinite(d).sum()),
            "max_difference": float(np.nanmax(abs(d - ref))),
        }
    rec["active"] = allowed.sum(axis=0).tolist()
    rec["qualified"] = x["enabled"].sum(axis=0).tolist()
    rec["forecast_times"] = int(np.isfinite(x["hold"][:, :, 0]).sum())
    rec["hours"] = int(np.isfinite(x["truth"]).sum())
    path = OUTPUT / "season24.npz"
    np.savez(path, **x)
    rec["arrays"] = fingerprint(path)
    (OUTPUT / "yearinputs.json").write_text(
        json.dumps(rec, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    build()
