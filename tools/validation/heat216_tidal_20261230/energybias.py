"""Post-verification heat residuals. No new river trajectory is produced here."""

import os
import sys
import tomllib
from contextlib import closing
from pathlib import Path

import numpy as np
from fdmr_plugins.transport.surface_exchange import MissingWeather
from records import ROOT, load

MARINE = ROOT.parent / "delta_marine_air_20261230"
sys.path[:0] = [str(MARINE), str(MARINE.parent / "delta_west_air_20261230")]
from fetch import stamp
from freeze import CODES, CONFIG, connect, stations
from join import fingerprint
from verify import ARCHIVE, match, measurements

PAIRS = load(ROOT / "coherentbias.json")
SEASON = load(MARINE / "forecasts.json")
WINDS = load(MARINE / "join-frozen.json")
U = Path(os.environ["U"])
SKY = Path(os.environ["X"]) / "marineair"
EARLY = load(ROOT.parent / "heat216_residence_20261230/thermblocks.json")["earlier"][
    "sites"
]
META = tomllib.loads(CONFIG.read_text())["temperature"]["scalars"]
FIELDS = ("air_temperature", "dew_point", "wind_speed", "cloud_cover")
SIGNS = (
    "energy",
    "air",
    "dew",
    "wind",
    "sun",
    "only_air",
    "only_dew",
    "only_wind",
    "only_cloud",
)


def archive(day, name=""):
    with np.load(SKY / (day + name + ".npz"), allow_pickle=False) as raw:
        return {k: raw[k] for k in raw.files}


def pressure(day, digest, times):
    w, x = Path(os.environ["W"]), Path(os.environ["X"])
    src = (
        x / "season/09-18"
        if day == "09-18"
        else (w if day == "11-19" else w / day) / "wired"
    ) / "operated-quality.json"
    assert stamp(src) == digest
    data = load(src)
    indices = (times - data["start"]) // 900
    np.testing.assert_array_equal(times, data["start"] + indices * 900)
    return np.array(data["weather"]["air_pressure"])[indices]


def calculate(times, temp, forecast, obs, issue):
    def components(fields):
        service = MissingWeather(fields, fields, times, META, issue)
        return np.array([service.flux(j, v) for j, v in enumerate(temp)]), service.sun

    forced, sun = components(forecast)
    checked, light = components(obs)
    values = [
        forced - checked,
        *[forecast[k] - obs[k] for k in FIELDS[:3]],
        sun - light,
    ]
    for field in FIELDS:
        changed = forecast | {field: obs[field]}
        flux, _ = components(changed)
        values.append(forced - flux)
    return np.array(values).T


def verify(day, db):
    q = PAIRS["issues"][day]
    issue = q["issue"]
    meta = SEASON["runs"][day]
    air = archive(day)
    wind = archive(day, "-join")
    assert meta["issue"] == WINDS[day]["issue"] == issue
    assert (
        fingerprint(air) == meta["fields_sha256"]
        and fingerprint(wind) == WINDS[day]["series_sha256"]
    )
    np.testing.assert_array_equal(air["times"], wind["times"])
    np.testing.assert_array_equal(
        air["air_temperature_L"], wind["air_temperature_current"]
    )
    support = load(ROOT / "tidalreach.json")["issues"][day]["meta"]
    source = U / "extended" / (day + "-targets.npz")
    assert stamp(source) == q["receipt"] == support["extended"]
    limit = issue + (332 if day == "11-19" else 334) * 3600
    keep = air["times"] <= limit
    times = air["times"][keep]
    assert times[0] > issue and np.all(np.diff(times) == 10800)
    with np.load(source, allow_pickle=False) as model:
        pos = np.searchsorted(model["times"], times)
        np.testing.assert_array_equal(model["times"][pos], times)
        ids = [list(model["names"]).index("cdec:" + x) for x in EARLY]
        temp = model["channel"][np.ix_(pos, ids)].mean(axis=1)
        expected = model["channel_flux"][np.ix_(pos, ids)]
        original = model["channel"][np.ix_(pos, ids)]
    sky = {k: air[k + "_L"][keep, 0] for k in FIELDS if k != "wind_speed"}
    sky.update(
        wind_speed=wind["wind_speed_current"][keep, 0],
        air_pressure=pressure(day, meta["packet"], times),
    )
    service = MissingWeather(sky, sky, times, META, issue)
    direct = np.array([service.flux(j, v) for j, v in enumerate(original)])
    np.testing.assert_allclose(direct, expected, rtol=0, atol=1e-8)
    row = {
        "issue": issue,
        "weather": meta["fields_sha256"],
        "wind": WINDS[day]["series_sha256"],
        "support": int(limit),
        "times": len(times),
        "days": {},
    }
    reports = {
        s: {k: measurements(db, stations()[s], k, issue, limit)[0] for k in FIELDS}
        for s in CODES[:3]
    }
    for window in (1800, 900):
        available = []
        for site in CODES[:3]:
            observed = {k: match(r, times, window)[0] for k, r in reports[site].items()}
            valid = np.isfinite(np.array(list(observed.values()))).all(axis=0)
            # Missing rows are excluded from the simultaneous diagnostic.
            values = np.full((len(times), len(SIGNS)), np.nan)
            if valid.any():
                observed["air_pressure"] = sky["air_pressure"]
                outcomes = calculate(
                    times[valid],
                    temp[valid],
                    {k: v[valid] for k, v in sky.items()},
                    {k: v[valid] for k, v in observed.items()},
                    issue,
                )
                values[valid] = outcomes
            available.append(values)
        array = np.array(available)
        ok = np.isfinite(array[:, :, 0])
        assert np.all(np.isfinite(array) == ok[:, :, None])
        dates = (times - issue - 1) // 86400
        records = {}
        for d in range(14):
            chosen = (dates == d) & (ok.sum(axis=0) >= 2)
            means = None
            if chosen.sum() >= 4:
                across = np.nanmean(array[:, chosen], axis=0)
                means = dict(zip(SIGNS, across.mean(axis=0).tolist(), strict=True))
            records[str(d + 1)] = {
                "n": int(chosen.sum()),
                "complete": int(ok[:, chosen].sum()),
                "errors": means,
            }
        row["days"][str(window)] = records
    return row


def run():
    import json

    db = Path(os.environ["REF"])
    assert (
        stamp(db) == ARCHIVE == PAIRS["archive"] and ARCHIVE != SEASON["issue_archive"]
    )
    assert stamp(CONFIG) == SEASON["config_sha256"]
    with closing(connect(db)) as connection:
        record = {day: verify(day, connection) for day in PAIRS["issues"]}
    (U / "energybias.json").write_text(
        json.dumps(record, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
