"""Shifted launches, matched clocks, four forecast-pressure mechanisms. Offline."""

import json
from pathlib import Path

import numpy as np
from pyproj import Transformer

from atmos import ALTERNATE, DATES, GRID, LEADS, H
from barometer import GRAVITY, RHO, compare, memory
from forecast_strait import STORE
from outage import KEPT
from score_strait import DAYS, panel
from shore import metadata
from support_strait import LEVELS, dump, number, read, timestamp

NAMES = ("inverse", "slow", "relative", "gradient")


def indicated(day, offset):
    issue = timestamp(day)
    x = [
        number(i["v"]) * 100
        for i in read(day + "-pressure")["data"]
        if i["f"] == "0,0,0"
        and offset * H - H < timestamp(i["t"]) - issue <= offset * H
        and np.isfinite(number(i["v"]))
    ]
    return float(np.mean(x)) if len(x) >= 8 else None


def lever():
    project = Transformer.from_crs("EPSG:4326", "EPSG:32610", always_xy=True)
    site = metadata()
    xy = np.array([project.transform(site[s]["lon"], site[s]["lat"]) for s in LEVELS])
    offshore = np.array([project.transform(*c) for c in GRID])
    return np.minimum(
        np.linalg.norm(xy - xy[0], axis=1) / np.linalg.norm(offshore[0] - offshore[1]),
        1,
    )


def changes(p, mean, last):
    # One field for each of the 337 hours from launch through day fourteen.
    offshore = p[:, 0]
    slow = -(memory(offshore[1:], last, 24) - mean) / (RHO * GRAVITY)
    immediate = -(offshore[1:] - mean) / (RHO * GRAVITY)
    relative = -memory(offshore[1:] - offshore[0], 0, 24) / (RHO * GRAVITY)
    blended = p[:, 0, None] + (p[:, 1] - p[:, 0])[:, None] * lever()
    gradient = -(memory(blended[1:], last, 24) - mean) / (RHO * GRAVITY)
    np.testing.assert_allclose(gradient[:, 0], slow)
    return {
        "inverse": immediate[:, None],
        "slow": slow[:, None],
        "relative": relative[:, None],
        "gradient": gradient,
    }


def fields(day):
    d = json.loads(Path("weather-" + day + ".json").read_bytes())
    stamps = d["fields"]
    info = d.get("earlier", {})
    if (
        info.get("hours", 0) < 58
        or [r["lead"] for r in stamps] != LEADS
        or not all(
            r.get("eligible") and r["latest_timestamp"] <= timestamp(day) + 9 * H
            for r in stamps
        )
    ):
        return None, {"missing": True}
    assert timestamp(info["last_hour"]) <= timestamp(day) + 8 * H
    p = np.column_stack(
        [
            np.interp(np.arange(346), LEADS, [r["pressure"][j] for r in stamps])
            for j in range(2)
        ]
    )
    check = {}
    if (a := indicated(day, 0)) is not None and (b := indicated(day, 8)) is not None:
        check = {
            "obs00": a,
            "obs08": b,
            "level_00_pa": (p[0] - a).tolist(),
            "level_08_pa": (p[8] - b).tolist(),
            "change_error_pa": (p[8] - p[0] - (b - a)).tolist(),
        }
    return changes(p[9:], info["mean_pa"], info["recent_pa"]), check


def report(days, targets, forecasts, valid, has_met, names):
    out = {"days": days, "weather": has_met.tolist(), "ready": valid.tolist()}
    paired = valid & has_met[:, None] & (np.isfinite(targets).sum(1) >= 0.9 * 336)
    out["complete_by_site"] = paired.sum(0).tolist()
    for k in ("all", "six", "independent"):
        sites = {
            "all": np.ones(len(LEVELS), dtype=bool),
            "six": KEPT,
            "independent": paired.sum(0) >= 4,
        }[k]
        ok = has_met & valid[:, sites].all(1) if k != "independent" else has_met
        issues = [d for d, a in zip(days, ok) if a]
        stations = np.array(LEVELS)[sites].tolist()
        out[k] = {"issues": issues, "stations": stations}
        if ok.sum() < 4 or not stations:
            out[k]["missing"] = "under four starts"
            continue
        scored = compare(targets, forecasts, ok, sites, names)
        daily = panel(
            targets[ok][:, :, sites],
            {name: v[ok][:, :, sites] for name, v in forecasts.items()},
            DAYS,
            stations,
        )
        out[k].update(scored)
        out[k]["daily"] = {key: row["models"] for key, row in daily.items()}
    return out


def run(
    year,
    add=(),
    functions=fields,
    names=NAMES,
    base="repeat",
    group=None,
    reference=None,
):
    sample = "develop" if year == 2023 else "transfer"
    staged = np.load(STORE / f"outage-{sample}-1.npz")
    days = sorted(
        [
            d
            for d in (group if group else ALTERNATE + list(add))
            if d.startswith(str(year))
        ]
    )
    t = [timestamp(d) + 9 * H for d in days]
    idx = np.searchsorted(staged["origins"], t)
    np.testing.assert_array_equal(staged["origins"][idx], t)
    tide = staged["long"][idx]
    obs = staged["obs"][idx].copy()
    valid = staged["valid"][idx]
    obs[~np.broadcast_to(valid[:, None, :], obs.shape)] = np.nan
    forecasts = {"control": tide, "published": staged["published"][idx]}
    for key in names:
        forecasts[key] = np.full_like(tide, np.nan)
    audit = {}
    met = np.zeros(len(days), dtype=bool)
    for i, day in enumerate(days):
        a, audit[day] = functions(day)
        if a is None:
            continue
        met[i] = True
        for key in names:
            forecasts[key][i] = tide[i] + a[key]
    if reference:
        forecasts["parent_tide"] = forecasts["control"]
        forecasts["control"] = forecasts.pop(reference)
        names = tuple(k for k in names if k != reference)
    out = report(days, obs, forecasts, valid, met, names)
    out["pressure_check"] = audit
    np.savez_compressed(
        STORE / f"{base}-{year}.npz",
        issues=np.array(days),
        eligible=valid & met[:, None],
        obs=obs,
        **forecasts,
    )
    dump(f"{base}-{year}", out)
    for panel_name in ("all", "six", "independent"):
        panel = out[panel_name]
        if "results" in panel:
            print(
                year,
                base,
                panel_name,
                [
                    (
                        m,
                        round(float(v["equal_rmse"] * 100), 2),
                        panel.get(m, {}).get("passed"),
                    )
                    for m, v in panel["results"]["whole"]["models"].items()
                ],
            )


def test_common_offset():
    # Model-only pressure increase cancels exactly in the relative arm.
    a = np.full((337, 2), 101325.0)
    b = changes(a, 101325.0, 101325.0)
    c = changes(a + 50, 101325.0, 101325.0)
    np.testing.assert_allclose(c["relative"], b["relative"])
    assert np.all(c["inverse"] < b["inverse"])


def test_linear_head():
    p = np.full((337, 2), 101325.0)
    p[:, 1] -= 100
    z = changes(p, 101325.0, 101325.0)
    np.testing.assert_allclose(z["gradient"][:, 0], 0, atol=1e-10)
    assert z["gradient"][-1, -1] > 0.009


if __name__ == "__main__":
    for yr in (2023, 2024):
        run(yr)
        run(yr, DATES, base="combined")
