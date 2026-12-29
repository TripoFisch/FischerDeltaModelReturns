"""Chronological calibration by prelaunch level and relative variation."""

import csv
import sys
from collections import defaultdict
from statistics import fmean

import numpy as np
from bands import limits

from seq41 import EVAL
from width41 import check, readcase
from window41 import DATES, FORE, PRIOR, SRC, content, guard, load, verify, write


def train(c):
    check("point.sha256")
    assert c in EVAL
    bank = load("inputs.json")["cases"]
    cutoff = bank[c]["issue"] - 86400
    past = sorted(
        (v["issue"], k) for k, v in bank.items() if v["issue"] + 900 * v["n"] <= cutoff
    )
    use = [k for t, k in past]
    assert c not in use
    seals = load("sealed.json")
    allow = guard()
    for k in DATES:
        path = PRIOR / "proof" / (k + "-match.npz")
        if k in use:
            allow.add(path)
        else:
            try:
                with path.open("rb"):
                    pass
            except PermissionError as e:
                assert str(e) == "blocked input"
            else:
                raise AssertionError("forbidden label")
    info = {}
    for k in [*use, c]:
        file = PRIOR / "work" / (k + "-train.npz")
        allow.add(file)
        data = verify(file, bank[k]["train"])
        assert data["t"][-1] == bank[k]["issue"]
        for site in seals[k]["meters"]:
            v = data["y"][-672:, SRC.index(site)]
            mean = np.nanmean(v)
            info[k, site] = [mean, np.nanstd(v) / mean]
    split = np.median([v for (k, s), v in info.items() if k != c], axis=0)
    groups = {a: tuple((v > split).astype(int).tolist()) for a, v in info.items()}
    examples = defaultdict(list)
    for k in use:
        station, y = readcase(k, bank[k], seals[k])
        for site in seals[k]["meters"]:
            j = SRC.index(site)
            m, d = groups[k, site]
            norm = np.hypot(station["scale"][0, j, 0], 0.10 * info[k, site][0])
            for day in range(14):
                sl = slice(96 * day, 96 * (day + 1))
                observed = y["y"][sl, j]
                ok = np.isfinite(observed)
                if ok.sum() < 0.8 * len(ok):
                    continue
                val = station["smooth"][sl, j][ok]
                assert np.all(observed[ok] > 0) and np.all(val > 0)
                error = (observed[ok] - val) / norm
                for a, b in ((m, d), (m, -1), (-1, d), (-1, -1)):
                    examples[day, a, b].append(error)
                examples[day, -2, -2].append(np.log(observed[ok] / val))
    quant = {key: limits(rows) for key, rows in examples.items() if len(rows) >= 10}
    xp = verify(FORE / (c + "-sealed.npz"), seals[c]["hash"])
    row = np.full((14, 43, 6, 2), np.nan)
    low = {}
    missed = 0
    for site in seals[c]["meters"]:
        m, d = groups[c, site]
        low[site] = [m, d]
        j = SRC.index(site)
        norm = np.hypot(xp["scale"][0, j, 0], 0.10 * info[c, site][0])
        for day in range(14):
            pool = quant[day, -1, -1]
            slots = [(day, m, -1), (day, -1, d), (day, m, d)]
            missed += sum(s not in quant for s in slots)
            subsets = [quant.get(s, pool) for s in slots]
            row[day, j, :5] = norm * np.array(
                [pool, *subsets, np.mean([pool, subsets[-1]], axis=0)]
            )
            row[day, j, 5] = quant[day, -2, -2]
    np.savez(FORE / (c + "-regime.npz"), range=row)
    write(
        FORE / (c + "-regime.json"),
        {
            "sites": low,
            "split": split.tolist(),
            "dates": use,
            "fallback": missed,
            "opportunities": len(low) * 14 * 3,
            "hash": content({"range": row}),
        },
    )


def save():
    write("regime.json", {c: load(FORE / (c + "-regime.json")) for c in EVAL})


def score():
    check("group.sha256")
    original = load("inputs.json")["cases"]
    stages = load("sealed.json")
    cal = load("regime.json")
    target = load("sequential.json")
    methods = ("clip", "mean", "swing", "both", "pool", "log")
    with open("groups.csv", "w", newline="") as f:
        record = csv.writer(f, lineterminator="\n")
        record.writerow(
            [
                "case",
                "level",
                "swing",
                "focus",
                "band",
                "n",
                *[
                    k + "_" + q
                    for k in methods
                    for q in ("low", "high", "width", "score")
                ],
            ]
        )
        data = defaultdict(list)
        for c in EVAL:
            gates = cal[c]
            assert gates["dates"] == target[c]["eligible"]
            ref = {d: (l, h) for name, d, n, l, h in target[c]["rows"] if name == "ten"}
            q = verify(FORE / (c + "-regime.npz"), gates["hash"])["range"]
            xp, y = readcase(c, original[c], stages[c])
            v = verify(PRIOR / "work" / (c + "-train.npz"), original[c]["train"])["y"][
                -672:
            ]
            for site, (m, s) in gates["sites"].items():
                j = SRC.index(site)
                norm = np.hypot(xp["scale"][0, j, 0], 0.10 * np.nanmean(v[:, j]))
                for day in range(14):
                    sl = slice(96 * day, 96 * (day + 1))
                    z = y["y"][sl, j]
                    ok = np.isfinite(z)
                    if ok.sum() < 0.8 * len(z):
                        continue
                    x = xp["smooth"][sl, j][ok]
                    np.testing.assert_allclose(
                        q[day, j, 0], norm * np.array(ref[day + 1])
                    )
                    interval = x[None, None, :] + q[day, j, :, :, None]
                    interval[-1] = x[None, :] * np.exp(q[day, j, -1, :, None])
                    assert np.isfinite(interval).all()
                    width = []
                    for lo, hi in np.maximum(interval, 0):
                        assert np.all(hi >= lo)
                        err = np.maximum(0.0, np.maximum(z[ok] - hi, lo - z[ok]))
                        width.extend(
                            (
                                np.mean(z[ok] < lo) * 100,
                                np.mean(z[ok] > hi) * 100,
                                np.mean(hi - lo),
                                np.mean(hi - lo + 10 * err),
                            )
                        )
                    part = "five" if day < 5 else "d14" if day == 13 else "middle"
                    data[c, m, s, int(site == "PCT"), part].append(width)
        for k, v in sorted(data.items()):
            record.writerow([*k, len(v), *[round(fmean(u), 6) for u in zip(*v)]])


if __name__ == "__main__":
    if sys.argv[1] == "fit":
        train(sys.argv[2])
    else:
        {"save": save, "evaluate": score}[sys.argv[1]]()
