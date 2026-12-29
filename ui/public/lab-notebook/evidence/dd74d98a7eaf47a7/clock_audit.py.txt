"""Clock sensitivity for EMM only. Never modify, relabel or optimize an input."""

import tarfile
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import numpy as np
import qual
from diagnosis import tidal
from fdmr_adapters import cdec
from paired_review import metrics
from sonde import REPORT
from tidal_scores import BANDS

from decker_io import DATES, EMM, FR, TR, read, save, sha

FIXED = timezone(timedelta(hours=-8))
CIVIL = ZoneInfo("America/Los_Angeles")


def alternative(t):
    """Interpret a fixed-offset label as a civil label for diagnostic use only."""
    label = datetime.fromtimestamp(int(t), FIXED).replace(tzinfo=None)
    assert cdec.to_utc(label.strftime("%Y-%m-%d %H:%M")) == t
    mapped = label.replace(tzinfo=CIVIL)
    assert mapped.utcoffset() == mapped.replace(fold=1).utcoffset()
    value = int(mapped.timestamp())
    assert datetime.fromtimestamp(value, CIVIL).replace(tzinfo=None) == label
    return value


def daily(times, x, row):
    _, day, *observed = row
    out = {}
    for clock, zone in (("civil", CIVIL), ("fixed", FIXED)):
        start = datetime.fromisoformat("2026-" + day).replace(tzinfo=zone)
        end = start + timedelta(days=1)
        a, b = int(start.timestamp()), int(end.timestamp())
        assert b - a == 86400
        for edge in ("start", "end"):
            mask = (
                (times >= a) & (times < b)
                if edge == "start"
                else (times > a) & (times <= b)
            )
            y = x[mask & np.isfinite(x)]
            record = out[clock + "_" + edge] = {"n": len(y)}
            if len(y) == 96:
                stats = np.array([y.min(), y.mean(), y.max()])
                delta = abs(stats - np.array(observed).reshape(2, 3))
                record.update(
                    stats=stats.tolist(),
                    absolute_errors=delta.tolist(),
                    matches_rounded_upper=bool(delta[0, 1] <= 0.5),
                )
    return out


def compare(c, matched):
    with (
        np.load(FR / (c + "-observed.npz")) as original,
        np.load(TR / (c + "-margin.npz")) as control,
    ):
        t = original["t"]
        n = original["names"].tolist().index(EMM)
        x = original["actual"][:, n]
        y = control["y"][:, n]
        np.testing.assert_array_equal(control["t"], t)
    alternate = np.array([alternative(s) for s in t])
    assert np.all(np.diff(alternate) == 900)
    shifts = np.unique(alternate - t)
    assert shifts.tolist() == ([-3600] if c in DATES[:4] else [0])
    target, i, j = np.intersect1d(t, alternate, assume_unique=True, return_indices=True)
    assert np.array_equal(alternate[j], t[i])
    hours = (target - t[0] + 900) / 3600
    ok = np.isfinite(x[i]) & np.isfinite(x[j])
    if matched is not None:
        assert np.isfinite(matched).all() and matched.shape == x.shape
    results = {}
    for key, z in (("archived", i), ("civil", j)):
        masked = np.where(ok, x[z], np.nan)
        r = results[key] = {
            "tide": tidal(target, masked, y[i]),
            "summary": {
                d[1]: daily(t if key == "archived" else alternate, x, d)
                for d in REPORT
                if d[0] == c
            },
        }
        for name, (lo, hi) in BANDS.items():
            use = ok & (hours > lo) & (hours <= hi)
            block = r[name] = {"n": int(use.sum())}
            if use.sum() >= 24:
                block["control"] = metrics(y[i[use]], x[z[use]])
                if matched is not None:
                    block["endpoint"] = metrics(matched[i[use]], x[z[use]])
    if shifts[0] == 0:
        assert results["civil"] == results["archived"]
    return {
        "shift_seconds": shifts[0],
        "grid": len(t),
        "common_targets": len(target),
        "values": results,
    }


def run():
    assert cdec.SENSORS["specific_conductance"].number == 100
    archive = qual.ROOT / "matched-evidence.tar.gz"
    assert sha(archive) == qual.DIGEST
    names = read(qual.ROOT / "plan.json")["stations"]
    with tarfile.open(archive) as package:
        matched = {
            c: qual.paired(package, c, names)[2][:, names.index(EMM)]
            for c in qual.CASES
        }
    rows = {c: compare(c, matched.get(c)) for c in DATES}
    counts = {}
    for key in ("archived", "civil"):
        summary = [
            d for row in rows.values() for d in row["values"][key]["summary"].values()
        ]
        assert len(summary) == 6
        counts[key] = {
            k: sum(q[k].get("matches_rounded_upper", False) for q in summary)
            for k in summary[0]
        }
        print(key, counts[key])
    for c, row in rows.items():
        print(
            c,
            row["shift_seconds"],
            [
                (
                    round(v["whole"]["control"]["rmse"], 3),
                    round(v["tide"]["delay"], 3) if v["tide"] else None,
                )
                for v in row["values"].values()
            ],
        )
    save(
        "timestamp.json",
        {"qual_sha256": qual.DIGEST, "rounded": counts, "starts": rows},
    )


if __name__ == "__main__":
    run()
