"""Only the preceding three days of approved instantaneous station heights."""

from scipy.special import exprel
import numpy as np
from datetime import datetime, timedelta
import sys

from sources216 import CACHE, HERE, API, SITE, read, digest, report, fetch, urlencode


def cases():
    selected = {
        k: r for k, r in read(HERE / "scenes.json")["scenes"].items() if r["eligible"]
    }
    for r in read(HERE / "stage.json")["rows"]:
        if r["item"] not in selected:
            continue
        t = datetime.fromisoformat(r["when"])
        assert t.year in (2017, 2019, 2023) and 1 <= t.month <= 5
        begin = t - timedelta(hours=72)
        assert begin.year == t.year
        times = [d.strftime("%Y-%m-%dT%H:%M:%SZ") for d in [begin, t]]
        url = (
            API
            + "continuous/items?"
            + urlencode(
                dict(
                    monitoring_location_id=SITE,
                    datetime="/".join(times),
                    parameter_code="00065",
                    limit=500,
                    f="json",
                )
            )
        )
        yield (
            t.date().isoformat(),
            t,
            r,
            url,
            CACHE / (t.date().isoformat() + "-prior.json"),
        )


def acquire():
    for day, t, r, url, path in cases():
        # Keep the historical first-nine support, including its missing later dates.
        if day > "2023-01-22":
            break
        try:
            data = fetch(url, path, 1600000)
            print(
                day,
                len(data["features"]),
                set(x["properties"]["parameter_code"] for x in data["features"]),
                flush=True,
            )
            if any(link["rel"] == "next" for link in data["links"]):
                break
        except (OSError, AssertionError, ValueError) as exc:
            print(day, type(exc).__name__, getattr(exc, "code", None), flush=True)
            if getattr(exc, "code", None) == 429:
                break


def history(raw, time, height):
    assert not any(v["rel"] == "next" for v in raw["links"])
    samples = []
    skipped = 0
    for r in raw["features"]:
        p = r["properties"]
        assert p["monitoring_location_id"] == SITE and p["parameter_code"] == "00065"
        assert (p["unit_of_measure"], p["statistic_id"]) == ("ft", "00011")
        t = datetime.fromisoformat(p["time"])
        when = (t - time).total_seconds()
        assert -72 * 3600 <= when < 0
        if p["qualifier"] or p["approval_status"] != "Approved" or p["value"] is None:
            skipped += 1
            continue
        samples.append((when, float(p["value"])))
    samples.sort()
    if not samples:
        return None, dict(available=False, reason="no eligible samples")
    t, h = np.asarray(samples).T
    assert (
        np.all(np.diff(t) > 0)
        and t[-1] == height["prior_s"]
        and h[-1] == height["prior"]
    )
    gap = float(max(np.diff(np.r_[-72 * 3600, t, 0.0])))
    info = dict(n=len(t), excluded=skipped, max_gap_seconds=gap, available=gap <= 1800)
    if gap > 1800:
        return None, info
    # The observed overpass stage is shared by every arm. No future value
    # enters the lag history except the common same-time interpolation.
    x = np.r_[t, 0.0]
    z = np.r_[h, height["value"]] * 0.3048
    zero = read(HERE / "reference.json")["forward"]["usgs"]["converted_m"]
    return (x, z + zero), info


def response(t, h):
    assert np.all(np.diff(t) > 0)
    counts = dict(symmetric=h[0], day=h[0], drain=h[0], fill=h[0])
    for dt, before, after in zip(np.diff(t), h[:-1], h[1:]):
        for k, s in counts.items():
            frac = dt / (86400 if k == "day" else 172800)
            trial = (
                after + (s - before) * np.exp(-frac) - (after - before) * exprel(-frac)
            )
            assert (
                min(before, after, s) - 1e-10 <= trial <= max(before, after, s) + 1e-10
            )
            if k == "drain":
                trial = max(trial, after)
            if k == "fill":
                trial = min(trial, after)
            counts[k] = trial
    assert (
        counts["fill"] <= counts["symmetric"] + 1.0e-9
        and counts["symmetric"] <= counts["drain"] + 1.0e-9
    )
    return dict(instant=h[-1], **counts, peak=h.max())


def check():
    t = np.array([-1800.0, -900.0, 0.0])
    assert set(response(t, np.full(3, 4.0)).values()) == {4.0}
    p = response(t, np.array([0.0, 2.0, 0.0]))
    assert (
        p["fill"] == 0 and 0 < p["symmetric"] < p["day"] < p["drain"] < p["peak"] == 2.0
    )
    return True


def run():
    out = {}
    for day, t, r, url, path in cases():
        if not path.exists():
            out[day] = dict(
                url=url,
                support=dict(
                    available=False, reason="not captured after service limit"
                ),
            )
            continue
        values, info = history(read(path), t, r["height_ft"])
        out[day] = dict(support=info, url=url, sha256=digest(path))
        if values is None:
            continue
        x, z = values
        out[day].update(levels_m=response(x, z), change_m=float(z[-1] - z[0]))
    return dict(tests=check(), dates=out)


if __name__ == "__main__":
    assert __debug__
    if "fetch" in sys.argv:
        acquire()
    else:
        d = run()
        print([day for day, x in d["dates"].items() if not x["support"]["available"]])
        report(d, "memory")
