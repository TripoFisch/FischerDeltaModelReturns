"""Validate all clocks and older controls before forming a common-score sample."""

import csv
from hashlib import sha256

import numpy as np
from catalog import LATER, OLD, SRC, TRACE, content, read
from review import compact

from collect import C37, C39, CAL, RECENT
from stationfit import CUTS, FIELDS

BANDS = {
    "whole": (0, 1344),
    "five": (0, 480),
    "next": (480, 1344),
    "week2": (672, 1344),
    "d14": (1248, 1344),
}
CHALLENGE = [
    "hold",
    "compound",
    "wide",
    "fade",
    "span",
    "retained",
    "turn",
    "other",
    "test2",
    "test3",
    "phase",
    "median",
    "misplaced",
    "local",
    "level",
    "persistent",
]


def fetch(c, stage):
    with np.load(LATER / (c + "-match.npz")) as z:
        truth = dict(z)
    assert content(truth) == stage["target"]
    np.testing.assert_array_equal(
        truth["t"], stage["issue"] + 900 * np.arange(1, stage["n"] + 1)
    )
    return truth


def retrieve(c, cut, seal, truth):
    with np.load(TRACE / (c + "-" + cut + ".npz")) as z:
        p = dict(z)
    assert content(p) == seal["hash"]
    np.testing.assert_array_equal(p.pop("t"), truth["t"])
    assert seal["cutoff"] - seal["shift"] + 900 * (1 + CUTS[cut]) == truth["t"][0]
    assert list(p) == FIELDS
    return p


def report(c, stage, decisions):
    truth = fetch(c, stage)
    y = truth["y"]
    main = []
    shifts = []
    for cut, seal in decisions.items():
        p = retrieve(c, cut, seal, truth)
        primary = cut == "full"
        if primary:
            strict = {i for i, d in enumerate(seal["sites"]) if d["strict"]}
            relaxed = {i for i, d in enumerate(seal["sites"]) if d["relaxed"]}
            if c in RECENT:
                p.update(
                    base=truth["base"], archive=np.broadcast_to(truth["held"], y.shape)
                )
        else:
            strict, relaxed = map(set, seal["sites"])
        assert set(np.flatnonzero(np.isfinite(p["fade"][0]))) == strict | relaxed
        for band, (a, b) in BANDS.items():
            if not primary and band not in ("five", "whole"):
                continue
            x = y[a:b]
            ok = np.isfinite(x)
            count = ok.sum(0)
            scores = {}
            for key, v in p.items():
                if not primary and key not in CHALLENGE:
                    continue
                err = np.where(ok, v[a:b] - x, 0.0)
                scores[key] = np.sqrt((err * err).sum(axis=0) / np.maximum(1, count))
            for j, n in enumerate(count.tolist()):
                if n < 24:
                    continue
                rms = {
                    k: round(float(v[j]), 6)
                    for k, v in scores.items()
                    if np.isfinite(v[j])
                }
                if primary:
                    main.append(
                        {
                            "case": c,
                            "index": j,
                            "band": band,
                            "n": n,
                            "dense": j in strict,
                            "hourly": j in relaxed,
                            "full": n >= 0.8 * len(x),
                            "rms": rms,
                        }
                    )
                elif j in strict and n >= 0.8 * len(x):
                    shifts.append([c, j, band, n, cut, *[rms[k] for k in CHALLENGE]])
    return main, shifts


def same(a, b):
    return abs(float(a) - float(b)) < 0.0001


def controls(rows):
    key = lambda r: (r["case"], r["index"], r["band"])
    ix = {key(r): r for r in rows}
    assert len(ix) == len(rows)
    original = read(C39 / "handoff.json")["rows"]
    for c, j, b, n, scores in original:
        r = ix[c, j, b]
        assert r["n"] == n and r["dense"] and r["full"]
        assert all(same(r["rms"][k], a) for k, a in scores.items()), (
            c,
            j,
            b,
            scores,
            r,
        )
    historical = {}
    for dates, file in [
        (("2017-04-01", "2017-09-01", "2022-04-01"), "confidence-error-current.csv"),
        (
            ("2018-04-01", "2018-09-01", "2023-04-01", "2023-09-01"),
            "confirm-error-current.csv",
        ),
    ]:
        assert set(dates) <= set(CAL)
        with (OLD / file).open() as f:
            header = next(f)
            entries = [s for s in f if s.startswith(tuple(d + "," for d in dates))]
        grouped = {}
        for x in csv.DictReader([header, *entries]):
            assert x["test"] == "current"
            m = x["method"]
            if m not in ("hold", "mean", "normalfull"):
                continue
            b = "five" if x["band"] == "first" else x["band"]
            if b not in BANDS:
                continue
            k = x["date"], SRC.index(x["site"]), b
            v = grouped.setdefault(k, {"n": int(x["count"])})
            assert m not in v and v["n"] == int(x["count"])
            v[m] = float(x["value"])
        verified = []
        missed = []
        for k, v in grouped.items():
            assert len(v) == 4
            if k not in ix or not ix[k]["dense"] or not ix[k]["full"]:
                missed.append([*k, "not supported"])
                continue
            r = ix[k]
            if r["n"] == v["n"] and all(
                same(r["rms"][i], v[j])
                for i, j in [("hold", "hold"), ("mean", "mean"), ("wide", "normalfull")]
            ):
                verified.append(list(k))
                r["historical"] = True
            else:
                missed.append([*k, "clock or baseline", v])
        historical[file] = {
            "dates": dates,
            "digest": sha256((header + "".join(entries)).encode()).hexdigest(),
            "rows": len(grouped),
            "reproduced": len(verified),
            "excluded": missed,
        }
    previous = read(C37 / "transfer.json")["rows"]
    names = read(C37 / "launches.json")["receipts"]
    for old in previous:
        c, j, b = key(old)
        r = ix[c, j, b]
        assert r["n"] == old["n"] and names[c]["names"][j] == old["station"]
        assert same(r["rms"]["base"], old["rms"]["base"])
        assert ("archive" in old["rms"]) == ("archive" in r["rms"])
        if "archive" in r["rms"]:
            assert same(r["rms"]["archive"], old["rms"]["archive"])
        if "recent" in old["rms"] and "hold" in r["rms"]:
            r["same_hold"] = same(old["rms"]["recent"], r["rms"]["hold"])
        if "point" in old["rms"]:
            r["rms"]["point"] = old["rms"]["point"]
        if "qual" in old:
            assert c in ("oct03", "oct18", "nov02") and j in (2, 3, 4, 5, 6, 8, 9)
            r["rms"]["qual"] = old["qual"]
            r["core"] = old["strict"]
    assert len(previous) == sum(
        r["case"] in RECENT and r["band"] != "next" for r in rows
    )
    return {
        "historical": historical,
        "previous": len(previous),
        "original": len(original),
    }


def main():
    cases = read("archive.json")["cases"]
    seals = read("fitted.json")["cases"]
    rows = []
    stress = []
    for c in CAL + RECENT:
        core, sens = report(c, cases[c], seals[c])
        rows.extend(core)
        stress.extend(sens)
    refs = controls(rows)
    compact("paired", {"validation": refs, "rows": rows})
    compact(
        "sensitivity",
        {"columns": ["case", "index", "band", "n", "cut", *CHALLENGE], "rows": stress},
    )
    print(
        refs["original"],
        refs["previous"],
        {k: (v["rows"], v["reproduced"]) for k, v in refs["historical"].items()},
    )
    print("pairs", len(rows), "sensitivity", len(stress))


if __name__ == "__main__":
    main()
