"""Freeze lead-by-lead conductivity intervals before measuring coverage after 2018."""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from bands import limits
from freeze import guard

from window41 import DATES, FORE, ORIG, PRIOR, SRC, checksum, load, verify, write

ARMS = ("weekly", "daily", "root", "pooled")
POINT = ("smooth", "hold")


def check(path):
    for item in Path(path).read_text().splitlines():
        hashed, k = item.split()
        assert checksum(k) == hashed


def readcase(c, r, seal):
    x = verify(FORE / (c + "-sealed.npz"), seal["hash"])
    y = verify(PRIOR / "proof" / (c + "-match.npz"), r["target"])
    np.testing.assert_array_equal(y["t"], x["t"])
    np.testing.assert_array_equal(y["t"], r["issue"] + 900 * np.arange(1, r["n"] + 1))
    return x, y


def samples(c, r, seal):
    x, y = readcase(c, r, seal)
    for j, site in enumerate(SRC):
        if site not in seal["meters"]:
            continue
        for d in range(14):
            sl = slice(96 * d, 96 * (d + 1))
            a = y["y"][sl, j]
            ok = np.isfinite(a)
            if ok.sum() < 0.8 * len(a):
                continue
            s = x["scale"][d, j]
            assert min(s) >= 5 and s[1] >= s[0]
            for point in POINT:
                e = a[ok] - x[point][sl, j][ok]
                assert np.isfinite(e).all()
                yield site, d + 1, s, point, e


def train():
    check("point.sha256")
    cases = load("inputs.json")["cases"]
    seals = load("sealed.json")
    allow = guard()
    for c in DATES:
        late = PRIOR / "proof" / (c + "-match.npz")
        if c in ORIG:
            allow.add(late)
        else:
            try:
                with late.open("rb"):
                    pass
            except PermissionError as exc:
                assert str(exc) == "blocked input"
            else:
                raise AssertionError("later labels open")
    data = defaultdict(list)
    for c in ORIG:
        for site, d, scale, k, e in samples(c, cases[c], seals[c]):
            for name, unit in zip(ARMS[:3], scale, strict=True):
                data[k, d, name, "all"].append(e / unit)
            data[k, d, "pooled", site].append(e / scale[0])
    interval = []
    for k in POINT:
        for day in range(1, 15):
            weekly = limits(data[k, day, "weekly", "all"])
            for name in ARMS:
                for site in SRC if name == "pooled" else ["all"]:
                    values = data[k, day, name, site]
                    if name == "pooled":
                        ends = (
                            np.mean([weekly, limits(values)], axis=0).tolist()
                            if len(values) >= 2
                            else weekly
                        )
                    else:
                        ends = limits(values)
                    assert ends[0] < ends[1]
                    interval.append([k, day, name, site, len(values), *ends])
    allow.add(Path("range.json").resolve())
    write(
        "range.json",
        {"dates": ORIG, "starts": interval, "blocked": len(DATES) - len(ORIG)},
    )


def score():
    check("bounds.sha256")
    obj = load("range.json")
    assert tuple(obj["dates"]) == ORIG
    table = {(k, d, a, s): (l, u) for k, d, a, s, n, l, u in obj["starts"]}
    cases = load("inputs.json")["cases"]
    seals = load("sealed.json")
    total = 0
    with open("bands.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            ["case", "station", "day", "n", "point"]
            + [k + "_" + j for k in ARMS for j in ("low", "high", "width", "score")]
        )
        for c in DATES[len(ORIG) :]:
            for site, d, scale, k, e in samples(c, cases[c], seals[c]):
                row = [c, site, d, len(e), k]
                for a, unit in zip(ARMS, [*scale, scale[0]], strict=True):
                    lo, hi = (
                        np.array(table[k, d, a, site if a == "pooled" else "all"])
                        * unit
                    )
                    score = (
                        hi
                        - lo
                        + 10 * np.mean(np.maximum(0.0, np.maximum(e - hi, lo - e)))
                    )
                    assert np.isfinite(score) and score >= hi - lo
                    row.extend(
                        [
                            int((e < lo).sum()),
                            int((e > hi).sum()),
                            round(hi - lo, 5),
                            round(score, 5),
                        ]
                    )
                out.writerow(row)
                total += 1
    print("interval rows", total)


if __name__ == "__main__":
    if sys.argv[1] == "train":
        train()
    else:
        assert sys.argv[1] == "score"
        score()
