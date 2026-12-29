"""Test sequential forecast intervals using elapsed historical labels only."""

import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from bands import limits

from width41 import check, samples
from window41 import (
    CALENDAR,
    DATES,
    FORE,
    ORIG,
    PRIOR,
    RECENT,
    SRC,
    blocked,
    content,
    guard,
    load,
    verify,
    write,
)

EVAL = CALENDAR + RECENT
ARMS = ("weekly", "daily", "four", "fourday", "short", "ten")


def scale():
    check("point.sha256")
    cases = load("inputs.json")["cases"]
    meter = load("sealed.json")
    hashes = {}
    allow = guard()
    for c in DATES:
        train = PRIOR / "work" / (c + "-train.npz")
        blocked(c, allow, [train])
        x = verify(train, cases[c]["train"])
        assert x["t"][-1] == cases[c]["issue"]
        q = verify(FORE / (c + "-sealed.npz"), meter[c]["hash"])
        dyn = np.full((14, 43, 4), np.nan)
        for j, site in enumerate(SRC):
            if site not in meter[c]["meters"]:
                continue
            history = x["y"][-672:, j]
            chunks = history[-600:].reshape(6, 100)
            n = np.isfinite(chunks).sum(axis=1)
            means = np.where(
                n >= 80, np.nansum(chunks, axis=1) / np.maximum(n, 1), np.nan
            )
            for day in range(1, 15):
                lag = min(2, day)
                diff = means[lag:] - means[:-lag]
                movement = (
                    np.sqrt(np.nanmean(diff**2))
                    if np.isfinite(diff).sum() >= 4
                    else 0.0
                )
                s, d = q["scale"][day - 1, j, :2]
                dyn[day - 1, j] = [
                    s,
                    d,
                    np.hypot(s, movement),
                    np.hypot(s, 0.10 * np.nanmean(history)),
                ]
        stuff = {"x": dyn}
        np.savez(FORE / (c + "-scale.npz"), **stuff)
        hashes[c] = content(stuff)
    allow.add(Path("units.json").resolve())
    write("units.json", hashes)


def train(c):
    check("point.sha256")
    assert c in EVAL
    cases = load("inputs.json")["cases"]
    seals = load("sealed.json")
    hashes = load("units.json")
    cutoff = cases[c]["issue"] - 86400
    past = sorted(
        (v["issue"], k) for k, v in cases.items() if v["issue"] + 900 * v["n"] <= cutoff
    )
    chosen = [k for t, k in past]
    assert set(ORIG).issubset(chosen) and c not in chosen
    allow = guard()
    library = defaultdict(list)
    for key in DATES:
        path = PRIOR / "proof" / (key + "-match.npz")
        if key in chosen:
            allow.add(path)
        else:
            try:
                with path.open("rb"):
                    pass
            except PermissionError as exc:
                assert str(exc) == "blocked input"
            else:
                raise AssertionError("later target available")
    for k in chosen:
        q = verify(FORE / (k + "-scale.npz"), hashes[k])["x"]
        for site, d, scale, mode, e in samples(k, cases[k], seals[k]):
            if mode != "smooth":
                continue
            old = q[d - 1, SRC.index(site)]
            np.testing.assert_array_equal(old[:2], scale[:2])
            for arm, unit in zip(ARMS, [*old[:2], *old], strict=True):
                if arm.startswith("four") and k not in chosen[-4:]:
                    continue
                library[arm, d].append(e / unit)
    assert len(library) == 14 * len(ARMS)
    rows = [
        [a, d, len(vals), *limits(vals)] for (a, d), vals in sorted(library.items())
    ]
    path = FORE / (c + "-range.json")
    write(
        path,
        {
            "eligible": chosen,
            "latest": max(cases[k]["issue"] + 900 * cases[k]["n"] for k in chosen),
            "cutoff": cutoff,
            "rows": rows,
        },
    )


def combine():
    check("bounds.sha256")
    fixed = {
        (d, a): (l, u)
        for k, d, a, site, n, l, u in load("range.json")["starts"]
        if k == "smooth" and a in ("weekly", "daily")
    }
    bank = {c: load(FORE / (c + "-range.json")) for c in EVAL}
    for r in bank.values():
        assert r["latest"] <= r["cutoff"]
        if len(r["eligible"]) == 4:
            for a, d, n, l, u in r["rows"]:
                if a in ("weekly", "daily"):
                    np.testing.assert_allclose(
                        (l, u), fixed[d, a], rtol=1e-12, atol=1e-12
                    )
    write("sequential.json", bank)


def score():
    check("seq.sha256")
    cases = load("inputs.json")["cases"]
    seals = load("sealed.json")
    hashes = load("units.json")
    bank = load("sequential.json")
    with open("reliability.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            ["case", "station", "day", "n"]
            + [k + "_" + j for k in ARMS for j in ("low", "high", "width", "score")]
        )
        for c in EVAL:
            q = verify(FORE / (c + "-scale.npz"), hashes[c])["x"]
            bounds = {(a, d): (l, u) for a, d, n, l, u in bank[c]["rows"]}
            for site, d, scale, mode, e in samples(c, cases[c], seals[c]):
                if mode != "smooth":
                    continue
                row = [c, site, d, len(e)]
                old = q[d - 1, SRC.index(site)]
                for a, unit in zip(ARMS, [*old[:2], *old], strict=True):
                    lo, hi = np.asarray(bounds[a, d]) * unit
                    step = (
                        hi
                        - lo
                        + 10 * np.mean(np.maximum(0.0, np.maximum(e - hi, lo - e)))
                    )
                    row.extend(
                        [
                            int((e < lo).sum()),
                            int((e > hi).sum()),
                            round(hi - lo, 5),
                            round(step, 5),
                        ]
                    )
                out.writerow(row)


if __name__ == "__main__":
    if sys.argv[1] == "train":
        train(sys.argv[2])
    else:
        {"units": scale, "seal": combine, "score": score}[sys.argv[1]]()
