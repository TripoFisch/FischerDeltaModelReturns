"""Read only frozen inputs, normalize clocks and identify the observed profile."""

import hashlib
import json
from pathlib import Path

import numpy as np

from acquire import RAW, SITES


def digest(path):
    with Path(path).open("rb") as fp:
        return hashlib.file_digest(fp, "sha256").hexdigest()


def check(scope):
    recipe = Path(scope + ".sha256")
    for line in recipe.read_text().splitlines():
        h, p = line.split("  ")
        assert Path(p).name == p and digest(p) == h, p
    return digest(recipe)


def get(name):
    q = json.loads(Path(name + ".json").read_text())
    assert q["identity"] == check(name)
    return q


def finish(name, **data):
    with Path(name + ".json").open("x") as fp:
        fp.write(
            json.dumps(
                dict(identity=check(name), **data),
                indent=1,
                allow_nan=False,
                default=lambda x: x.item(),
            )
            + "\n"
        )


def checked(path):
    proof = json.loads((RAW / (path + ".proof")).read_text())
    assert digest(RAW / path) == proof["sha256"]
    return proof


def load(path):
    return json.loads((RAW / path).read_bytes())


def stamp(t):
    return int(np.datetime64(t, "m").astype(int))


def iso(t):
    return str(np.datetime64(int(t), "m")) + "Z"


def start(site):
    d = SITES[site]
    return stamp(d[:4] + "-" + d[4:6] + "-" + d[6:])


def noaa(site):
    info = load(site + ".json")["stations"][0]
    times = np.arange(start(site), start(site) + 28 * 1440, 6)
    if site == "SFB1319":
        times += 5
    if site == "SFB1324":
        # After a five-minute interval NOAA reported timestamps one minute earlier.
        times = np.r_[times, times[-1] + 6]
        times[times > stamp("2013-08-26 01:30")] -= 1
    chrono = {int(t): i for i, t in enumerate(times)}
    dep = info["deployments"]
    assert info["id"] == site and dep["orientation"] == "up"
    assert dep["sample_interval"] == 360 and dep["units"] == "meters"
    assert (
        stamp(dep["first_good_data"]) <= times[0]
        and stamp(dep["last_good_data"]) >= times[-1]
    )
    bins = info["bins"]["bins"]
    depths = [r["depth"] for r in bins]
    assert len(bins) >= 6 and np.all(np.diff(depths) < 0)
    assert [r["num"] for r in bins] == list(range(1, len(bins) + 1))
    assert all(r["qc_flag"] == 1 for r in bins)
    seen = np.zeros((len(times), len(bins)), bool)
    speed = np.full_like(seen, np.nan, dtype=float)
    direction = speed.copy()
    stamps = {}
    for w in range(4):
        raw = load(f"{site}-{w}.json")
        assert raw["metadata"]["id"].upper() == site
        for row in raw["data"]:
            text = row["t"]
            if text not in stamps:
                stamps[text] = stamp(text)
            dt = stamps[text] - start(site)
            ix = chrono[stamps[text]]
            j = int(row["b"]) - 1
            assert 0 <= j < len(bins) and w * 10080 <= dt < (w + 1) * 10080
            assert not seen[ix, j]
            seen[ix, j] = True
            if row["s"] is None or not str(row["s"]).strip():
                continue
            s = float(row["s"]) / 100
            if not np.isfinite(s) or s < 0 or s > 6:
                continue
            if s == 0:
                direction[ix, j] = 0
            else:
                if row["d"] is None or not str(row["d"]).strip():
                    continue
                d = float(row["d"])
                if not 0 <= d <= 360:
                    continue
                direction[ix, j] = d
            speed[ix, j] = s
    angle = float(dep["flood_direction_degrees"])
    theta = np.radians(direction - angle)
    along = speed * np.cos(theta)
    across = speed * np.sin(theta)
    audit = {
        "name": info["name"],
        "lat": info["lat"],
        "lon": info["lng"],
        "history_start": dep["first_good_data"],
        "history_end": dep["last_good_data"],
        "flood_degrees": angle,
        "bin_depth_m": depths,
        "nominal_bin_width_m": info["bins"]["bin_size"],
        "start_utc": iso(times[0]),
        "last_utc": iso(times[-1]),
        "pairs_expected": seen.size,
        "pairs_present": seen.sum(),
        "pairs_valid": np.isfinite(along).sum(),
        "valid_by_bin": np.isfinite(along).sum(0).tolist(),
    }
    if site == "SFB1323":
        ref = load("units.json")["data"]
        delta = []
        for row in ref:
            if row["s"] is None or not str(row["s"]).strip():
                continue
            j = (stamp(row["t"]) - times[0]) // 6
            assert row["b"] in (1, "1") and 0 <= j < 240
            if np.isfinite(speed[j, 0]):
                delta.append(abs(float(row["s"]) * (1852 / 3600) - speed[j, 0]))
        audit.update(
            unit_count=len(delta),
            max_unit_error_m_s=max(delta),
            median_unit_error_m_s=np.median(delta),
        )
        assert len(delta) > 100 and np.median(delta) < 0.01
    audit.update(
        expected_times=len(times),
        valid_by_fortnight=[
            int(
                np.isfinite(along[(times - start(site)) // 20160 == week, :-1])
                .all(1)
                .sum()
            )
            for week in (0, 1)
        ],
    )
    return times, along, across, audit
