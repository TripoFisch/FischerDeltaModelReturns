"""Native Golden Horn configuration and earlier, held and missing hydrograph checks."""

from pathlib import Path
import json
import sys
import tomllib

from fdmr_plugins import open_network
from paired import START, JOIN, END, ROOT, HERE, DAY, Snapshot, pair, stats, maxabs, save, candidate
import numpy as np

REGION = ROOT / "regions" / "bosporus"
SITE = "eyupsultan_halic"


def exercise(hist, fc, begin, end, join):
    def series(source, site, q, start, stop):
        assert source == "ispra"
        if q == "water_level":
            level = 0.30 if site == "BLACK_SEA_NORTH" else 0.0
            return [(t, level) for t in range(begin, end + 1, 3600)]
        if q == "water_level_forecast":
            return []
        assert site == SITE and q in ("discharge", "discharge_forecast")
        return [(t, v) for t, v in (hist if q == "discharge" else fc) if start <= t <= stop]

    driven = open_network.drive(REGION, "tidal", series, begin, (end - begin) // 120, now=join)
    assert len(driven.run.inflow) == 1
    index, series = driven.run.inflow[0]
    assert driven.net.node_ids[index] == "halic-head"
    assert any("modelled" in note and SITE in note for note in driven.notes)
    return np.asarray(series), driven.notes


def check(hist, fc, begin, end, join=None):
    values, notes = exercise(hist, fc, begin, end, join)
    support = [x for x in hist if begin <= x[0] and (join is None or x[0] <= join)]
    support += [x for x in fc if support[-1][0] < x[0] <= end]
    t, q = zip(*support)
    assert all(b - a == 3600 for a, b in zip(t, t[1:]))
    assert t[0] == begin and t[-1] <= end
    hourly = np.r_[q, np.full((end - t[-1]) // 3600, q[-1])]
    fraction = (np.arange(30) + 0.6) / 30.0
    expected = (hourly[:-1, None] + np.diff(hourly)[:, None] * fraction).ravel()
    err = maxabs(values - expected)
    assert err <= 1e-7 and np.isfinite(values).all() and values.min() > 0
    held = [note for note in notes if SITE in note and "held" in note]
    assert len(held) == int(t[-1] < end)
    return dict(
        **stats(values),
        first=begin,
        last=end,
        history_hours=len(hist),
        max_error=err,
        volume_m3=float(values.sum() * 120),
        forecast_hours=(t[-1] - join) // 3600 if join else 0,
        held_hours=(end - t[-1]) // 3600,
        notes=notes,
    )


def run(archive):
    cfg = tomllib.loads((REGION / "tidal.toml").read_text("utf8"))
    assert next(j for j in cfg["junctions"] if j["id"] == "halic-head")["inflow"] == candidate(SITE)
    assert cfg["network"]["theta"] == 0.6 and cfg["network"]["dt_s"] == 120
    hist = archive.data["ispra", SITE, "discharge"]
    assert all(row.tag == "om:scs" for row in hist)
    earlier = [(row.t, row.value) for row in hist if row.t < START]
    lo, hi = earlier[0][0], earlier[-1][0]
    result = dict(earlier=check(earlier, [], lo, hi))
    qualified = hi - lo >= 7 * DAY and max(v for t, v in earlier) >= 6.4
    result["earlier_storm"] = qualified
    if not qualified:
        result["synthetic_dry"] = check([(t, 3.2) for t, v in earlier], [], lo, hi)
        result["synthetic_pulse"] = check(
            [(t, 10.0 if 48 * 3600 < t - lo < 60 * 3600 else 3.2) for t, v in earlier], [], lo, hi
        )
    full = [(row.t, row.value) for row in hist if row.t >= JOIN - DAY]
    future = [(row.t, row.value) for row in archive.data["ispra", SITE, "discharge_forecast"]]
    # Force a conflicting value on either side of the join to catch accidental overwrites.
    for duration in (48, 0, 12):
        fc = [(JOIN, 901.0)] + future[:duration] if duration else []
        result[f"forecast_{duration}h"] = check(full + [(JOIN + 3600, 913.0)], fc, JOIN - DAY, END, JOIN)
    for key, broken, begin, expected in [
        ("absent", [], JOIN, "no routed discharge history"),
        ("gap", [(JOIN - 4 * DAY, 3.2), (JOIN, 3.2)], JOIN - 4 * DAY, "gap"),
    ]:
        try:
            exercise(broken, future, begin, END, JOIN)
        except ValueError as exc:
            assert expected in str(exc)
            result[key] = str(exc)
        else:
            raise AssertionError("missing inputs must fail")
    fresh, _ = pair("bosporus", archive, native=True)
    assert fresh == json.loads((HERE / "paired.json").read_bytes())["regions"]["bosporus"]
    result["paired_reproduced"] = True
    return result


if __name__ == "__main__":
    results = run(Snapshot(Path(sys.argv[1])))
    save("golden-horn", results)
    print(results)
