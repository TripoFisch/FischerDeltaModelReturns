"""Check observed temperature bands on daily water estimates, independent of fish detection."""

from pathlib import Path
import json
import sqlite3
import sys
import tomllib

import numpy as np

from memory import ARCHIVE, digest, readings, SITES
from trace_heat import KEYS
from sky import CONTROL

CONFIG = Path("regions/sf-bay-delta/fishing.toml")
METHODS = ("hold", "base", "L", "eligible", "paired")


def daily(t, table):
    # A quarter ending exactly at an hour belongs to that hour.
    assert np.all(t > 0) and np.all(t % 900 == 0)
    elapsed = (t - 1) // 3600
    rows = []
    for day in range(14):
        hours = []
        quarters = 0
        for h in range(day * 24, (day + 1) * 24):
            mask = elapsed == h
            if mask.sum() >= 3:
                hours.append(table[mask].mean(axis=0))
                quarters += int(mask.sum())
        if len(hours) >= 18:
            rows.append((day + 1, len(hours), quarters, np.mean(hours, axis=0)))
    return rows


def audit_arrays(root, key, original, reader):
    case = original[key]
    meta = case["meta"]
    origin = meta["issue"]
    end = int(origin + 3600 * meta["supported_h"])
    rows = []
    with (
        np.load(root / "switch" / (key + ".npz")) as a,
        np.load(root / "travelsky" / (key + ".npz")) as b,
    ):
        assert tuple(a["sites"]) == tuple(b["sites"]) == tuple(SITES)
        np.testing.assert_array_equal(a["times"], b["times"])
        np.testing.assert_array_equal(a["L"], b["L"])
        t = a["times"]
        q = 0
        for j, site in enumerate(SITES):
            target = case["metrics"]["all"].get(site)
            if not target or "hold" not in target:
                continue
            obs = readings(reader, site, origin - 25 * 3600, end)
            past = max(stamp for stamp in obs if stamp <= origin)
            timestamps = np.array(sorted(stamp for stamp in obs if stamp > origin))
            idx = np.searchsorted(t, timestamps)
            np.testing.assert_array_equal(t[idx], timestamps)
            y = np.array([obs[stamp][0] for stamp in timestamps])
            assert len(y) >= 48 and len(y) == target["hold"]["n"]
            columns = [
                np.full(len(idx), obs[past][0]),
                a["base"][idx, j],
                a["L"][idx, j],
                b["eligible"][idx, j],
                b["paired"][idx, j],
            ]
            for name, array in zip(METHODS, columns):
                assert np.isfinite(array).all()
                if name in target:
                    np.testing.assert_allclose(
                        np.sqrt(np.mean((array - y) ** 2)),
                        target[name]["rmse"],
                        atol=1.0e-11,
                        rtol=0.0,
                    )
            q += len(idx)
            for day, nh, nq, means in daily(
                timestamps - origin, np.column_stack([y, *columns])
            ):
                rows.append((key, site, day, nh, nq, means))
    return rows, q


def measures(rows, bands):
    result = dict(
        days=len(rows), hours=sum(r[3] for r in rows), quarters=sum(r[4] for r in rows)
    )
    if not rows:
        return result
    marks = np.array([r[0] for r in rows])
    table = np.vstack([r[5] for r in rows])
    y = table[:, 0]
    result["daily_rms_C"] = dict(
        zip(
            METHODS, np.sqrt(np.mean((table[:, 1:] - y[:, None]) ** 2, axis=0)).tolist()
        )
    )
    for title, (a, b) in bands.items():
        inside = (y >= a) & (y <= b)
        classes = result[title] = {}
        for test, ok in [
            ("all", np.ones(len(y), bool)),
            ("away", np.minimum(abs(y - a), abs(y - b)) > 0.3),
        ]:
            yes, no = ok & inside, ok & ~inside
            counts = dict(
                inside=int(yes.sum()),
                outside=int(no.sum()),
                starts_inside=len(set(marks[yes])),
                starts_outside=len(set(marks[no])),
            )
            counts["enough"] = (
                min(counts["inside"], counts["outside"]) >= 20
                and min(counts["starts_inside"], counts["starts_outside"]) >= 3
            )
            scores = counts["methods"] = {}
            for j, m in enumerate(METHODS, 1):
                called = (table[:, j] >= a) & (table[:, j] <= b)
                wrong_in = int((called & no).sum())
                wrong_out = int((~called & yes).sum())
                error = (
                    0.5 * (wrong_in / counts["outside"] + wrong_out / counts["inside"])
                    if yes.any() and no.any()
                    else None
                )
                scores[m] = dict(
                    correct_in=int((called & yes).sum()),
                    correct_out=int((~called & no).sum()),
                    false_in=wrong_in,
                    false_out=wrong_out,
                    balanced_error=error,
                )
                assert int(ok.sum()) == sum(
                    v for k, v in scores[m].items() if k != "balanced_error"
                )
            classes[test] = counts
    return result


def study(root, database):
    assert digest(database) == ARCHIVE
    fish = tomllib.loads(CONFIG.read_text())
    bands = dict(
        white=fish["white_sturgeon"]["caught_temperature_c"],
        green=fish["green_sturgeon"]["temperature_c"],
    )
    controls = json.loads(CONTROL.read_bytes())
    archive = sqlite3.connect(
        database.resolve().as_uri() + "?mode=ro&immutable=1", uri=True
    )
    cases = {k: audit_arrays(root, k, controls["issues"], archive) for k in KEYS}
    archive.close()
    n = sum(v[1] for v in cases.values())
    assert n == controls["common"]["all"]["n"] == 50345
    rows = [r for results, _ in cases.values() for r in results]
    output = dict(
        config=digest(CONFIG),
        bands=bands,
        paired_quarters=n,
        all=measures(rows, bands),
        by_issue={k: measures(v[0], bands) for k, v in cases.items()},
    )
    for name, lo, hi in [
        ("week_one", 1, 7),
        ("week_two", 8, 14),
        ("partial_day_14", 14, 14),
    ]:
        output[name] = measures([r for r in rows if lo <= r[2] <= hi], bands)
    result = True
    for species in bands:
        v = output["all"][species]["all"]
        losses = v["methods"]
        result &= v["enough"] and all(
            losses["eligible"]["balanced_error"] < losses[r]["balanced_error"]
            for r in ("hold", "base")
        )
    output["primary_passes"] = result
    return output


if __name__ == "__main__":
    print(json.dumps(study(*map(Path, sys.argv[1:])), indent=2, allow_nan=False))
