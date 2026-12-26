"""Directional wave moments at buoy 44065. Frequencies in Hz, directions from true north."""

import gzip
import subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from support import DATA


def fetch(job):
    year, directory, key = job
    name = f"44065{key}{year}.txt.gz"
    outfile = DATA / "twelfth" / name
    if outfile.exists():
        return
    url = f"https://www.ndbc.noaa.gov/data/historical/{directory}/{name}"
    r = subprocess.run(
        ["curl", "-fsSL", "--retry", "1", "--max-time", "55", url],
        capture_output=True,
        check=False,
    )
    if r.returncode:
        print(name, r.stderr[:120])
        return
    header = gzip.decompress(r.stdout).splitlines()[0]
    print(name, len(r.stdout), header[:65])
    outfile.write_bytes(r.stdout)


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as pool:
        list(
            pool.map(
                fetch,
                [
                    (year, d, k)
                    for year in (2012, 2022, 2024)
                    for d, k in (("swden", "w"), ("swdir", "d"), ("swr1", "j"))
                ],
            )
        )


def directions(year, t):
    from datetime import datetime, timezone

    def series(key):
        values = {}
        with gzip.open(DATA / "twelfth" / f"44065{key}{year}.txt.gz", "rt") as f:
            freq = np.array(f.readline().split()[5:], float)
            for row in f:
                if row.startswith("#"):
                    continue
                v = row.split()
                ts = datetime(*map(int, v[:5]), tzinfo=timezone.utc).timestamp()
                if t[0] - 10800 <= ts <= t[-1] + 10800:
                    values[ts] = np.array(v[5:], float)
        return freq, values

    f, a = series("w")
    fd, b = series("d")
    fr, c = series("j")
    assert np.array_equal(f, fd) and np.array_equal(f, fr)
    # Use NDBC's frequency bin widths. The first bin is centered at 0.02 Hz.
    df = np.select([f < 0.03, f < 0.1, f < 0.36], [0.01, 0.005, 0.01], 0.02)
    moments = []
    for ts in sorted(a.keys() & b.keys() & c.keys()):
        keep = (a[ts] >= 0) & (a[ts] < 999) & (b[ts] <= 360) & (c[ts] <= 100)
        energy = np.where(keep, a[ts] * df, 0.0)
        if energy.sum() <= 0:
            continue
        moment = (
            np.sum(energy * c[ts] * 0.01 * np.exp(1j * np.radians(b[ts])))
            / energy.sum()
        )
        moments.append((ts, moment.real, moment.imag))
    clock, x, y = np.array(moments).T
    j = np.searchsorted(clock, t)
    assert j.min() > 0 and j.max() < len(clock)
    v = np.interp(t, clock, x) + 1j * np.interp(t, clock, y)
    ok = (clock[j] - clock[j - 1] <= 10800) & (abs(v) > 1e-6)
    return np.angle(v), np.arccos(np.minimum(1, abs(v))), ok


def setup(event, cfg):
    import inlet
    import shore

    w = shore.conditions(event, cfg, [])
    a = {
        "sandy": "2012-10-28 06:00",
        "dec": "2022-12-20 00:00",
        "jan": "2024-01-08 00:00",
    }[event]
    t = inlet.stamp(a) + np.arange(len(cfg["sea"])) * 360
    direction, spread, valid = directions(a[:4], t)
    w["bearing"] = np.where(valid, direction, w["bearing"]).tolist()
    w["spread"] = np.where(valid, spread, 0.0).tolist()
    w["fallback"] = int((~valid).sum())
    return w
