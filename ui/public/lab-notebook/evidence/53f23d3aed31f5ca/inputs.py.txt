"""Rebuild measurement-time starting states. No verification readings are requested here."""

import json
import sqlite3
import sys
from pathlib import Path

import numpy as np
from memory import ARCHIVE, SITES, STEP, digest, oq, readings
from sky import prepare
from trace_heat import KEYS

HERE = Path(__file__).resolve().parent
COMBINED = HERE.parent / "delta_heat_events_20261230/combined.json"
WEATHER = HERE.parent / "delta_water_tags_20261230/paths.json"
N_DAY = 86400 // STEP
HISTORY = 7 * N_DAY
MODELS = ("base", "residual", "pair")
MET = ("air", "dew", "wind", "sun", "cloud")


def load(path):
    return json.loads(path.read_bytes())


def save(path, data):
    path.write_text(
        json.dumps(data, allow_nan=False, ensure_ascii=False, indent=2) + "\n"
    )


def database(db):
    if digest(db) != ARCHIVE:
        raise ValueError("Unexpected gauge database")
    return sqlite3.connect(db.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)


def observations(conn, site, stamps, issue):
    if not (
        len(stamps) == HISTORY
        and np.all(np.diff(stamps) == STEP)
        and stamps[-1] == issue
    ):
        raise ValueError("History must end at issue")
    rows = readings(conn, site, int(stamps[0]), issue)
    assert not rows or max(rows) <= issue
    values = np.array([rows.get(int(t), (np.nan,))[0] for t in stamps])
    return values, {
        "history": len(rows),
        "retrieved": sum(
            int(v[1] is not None and v[1] <= issue) for v in rows.values()
        ),
        "latest": max(rows, default=None),
    }


def generate(key, work, archive, conn, out):
    case, weather, old, meta = prepare(key, work, archive)
    _, water_digest, cfg, data, grid, flow, geometry, clock = case
    period = load(COMBINED)["issues"][key]["meta"]
    issue = int(meta["issue"])
    assert water_digest == period["water"] == old["water"]
    assert int(meta["cycle"]) < issue == data["issue"] == period["issue"]
    assert (
        old["supported_h"] == period["supported_h"] == (332 if key == "11-19" else 334)
    )
    n = int(4 * old["supported_h"])
    t = issue + STEP * np.arange(1 - HISTORY, n + 1)
    past = t[:HISTORY]
    assert past[-1] == issue
    at = np.searchsorted(clock, t)
    np.testing.assert_array_equal(t, clock[at])
    targets = {v["site"]: v["channel"] for v in cfg["temp_checks"]}
    columns = [grid.channel_ids.index(targets[site]) for site in SITES]
    v = flow.volume[np.ix_(at, columns)].astype(float)
    area = geometry.surface[np.ix_(at, columns)].astype(float)
    assert (
        np.isfinite(v).all()
        and np.isfinite(area).all()
        and min(v.min(), area.min()) > 0
    )
    depth = v / area

    # These are forecast atmospheric inputs after issue and past inputs up to it.
    idx = (t - weather["start"]) // STEP
    np.testing.assert_array_equal(weather["start"] + idx * STEP, t)
    assert idx[0] >= 0
    fields = {
        name: np.asarray(weather["weather"][name])[idx]
        for name in ("air_temperature", "dew_point", "wind_speed", "cloud_cover")
    }
    air = oq.surface_exchange.Atmosphere(fields, t, cfg["temperature"]["scalars"])
    matrix = np.stack([getattr(air, name) for name in MET], axis=1).astype(float)
    assert np.isfinite(matrix).all()
    z = np.empty((HISTORY, len(SITES)))
    meta["sites"] = {}
    for i, site in enumerate(SITES):
        z[:, i], record = observations(conn, site, past, issue)
        meta["sites"][site] = {**record, "channel": targets[site]}

    arrays = {
        "volume": v,
        "depth": depth,
        "air": matrix,
        "past": z,
        "clock": t,
        "sites": SITES,
    }
    meta.pop("ledger")
    meta["sources"] = {}
    for slug, names in (("heatevents/combined", MODELS), ("switch", ("L",))):
        path = archive / slug / (key + ".npz")
        meta["sources"][slug] = digest(path)
        info = load(path.with_suffix(".json"))
        assert info["water"] == water_digest and issue == info["issue"]
        with np.load(path) as bundle:
            assert list(bundle["sites"]) == list(SITES)
            np.testing.assert_array_equal(bundle["times"][:n], t[HISTORY:])
            for name in names:
                arrays[name] = bundle[name][:n, :].astype(float)
                assert np.isfinite(arrays[name]).all()
    np.savez(out / (key + ".npz"), **arrays)
    meta["array_sha256"] = digest(out / (key + ".npz"))
    save(out / (key + ".json"), meta)
    print(key, issue, meta["array_sha256"][:12], flush=True)


def run(work, archive, db, out):
    out.mkdir(exist_ok=True)
    conn = database(db)
    try:
        for key in KEYS:
            generate(key, work, archive, conn, out)
    finally:
        conn.close()


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
