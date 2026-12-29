"""Audit signed front movement on exact quarter hours and older station comparisons."""

import csv
import hashlib

import numpy as np

from catalog import OLD, SRC, TRACE, content, read
from review import LEADS, compact, forecast, measured, score


def before_after(c, precursor, target, meta):
    from catalog import EARLY

    with np.load(EARLY / f"{c}.npz") as z:
        assert content(dict(z)) == meta["train"]
        x = z["y"]
    table = {}
    for site in ("PCT", "MAL", "CSE", "ANH", "GZL"):
        j = SRC.index(site)

        def bins(y):
            data = []
            for p in range(0, len(y), 100):
                b = y[p : p + 100]
                n = int(np.isfinite(b).sum())
                data.append([n, round(float(np.nanmean(b)), 3) if n >= 75 else None])
            return data

        table[site] = {
            "previous": bins(x[-600:, j]),
            "targets": bins(target[:, j]),
            "motion": precursor.get(str(j)),
        }
    return table


def compare():
    forecast_data = read("front.json")["forecasts"]
    seals = read("freeze.json")["cases"]
    changes = []
    scenarios = []
    sequence = {}
    for c, m in read("catalog.json")["cases"].items():
        sequence[c] = None
        for cut in forecast_data[c]:
            record = forecast_data[c][cut]
            with np.load(TRACE / f"front-{c}-{cut}.npz") as v:
                trial = dict(v)
            assert (
                content(trial) == record["sha"]
                and record["end"] == seals[c][cut]["last"]
            )
            target = trial.pop("time")
            assert target[0] == seals[c][cut]["first"] > record["end"]
            ref = forecast(c, cut, m, seals)
            trial["product"] = ref["product"]
            trial["hold"] = ref["hold"]
            trial["basic"] = ref["basic"]
            y = measured(c, m)
            if cut == "full":
                sequence[c] = before_after(c, record["details"], y, m)
            for tag, (start, stop) in LEADS.items():
                if cut != "full" and tag not in ("five", "whole"):
                    continue
                for j, n, hr, v, bias in score(trial, y, start, stop):
                    if cut == "full":
                        changes.append([c, j, tag, n, v])
                    else:
                        scenarios.append([c, j, tag, n, cut, *[v[k] for k in KEEP]])
    compact(
        "changes", {"columns": ["issue", "index", "band", "n", "rms"], "rows": changes}
    )
    compact(
        "front-delay",
        {"header": ["issue", "index", "band", "n", "cut", *KEEP], "rows": scenarios},
    )
    compact("cycles", sequence)


KEEP = (
    "hold",
    "product",
    "traveling",
    "limited",
    "late",
    "agree",
    "rate",
    "attenuate",
    "fall",
)


def older():
    lookup = {
        (r["issue"], r["index"], r["band"]): r for r in read("review.json")["rows"]
    }
    sources = {}
    rows = []
    absent = []
    lookup_tag = {"whole": "whole", "first": "five", "d14": "d14", "week2": "week2"}
    for year, file in (
        ("2017", "confidence-error-current.csv"),
        ("2018", "confirm-error-current.csv"),
    ):
        snapshot = OLD / file
        with snapshot.open() as f:
            header = next(f)
            eligible = [
                s for s in f if s.startswith((year + "-04-01,", year + "-09-01,"))
            ]
        sources[file] = {
            "year": year,
            "count": len(eligible),
            "subset": hashlib.sha256((header + "".join(eligible)).encode()).hexdigest(),
        }
        cases = {}
        for r in csv.DictReader([header, *eligible]):
            assert r["test"] == "current"
            if r["band"] not in lookup_tag or r["method"] not in (
                "four",
                "hold",
                "normal",
                "normalfull",
                "mean",
            ):
                continue
            key = r["date"], SRC.index(r["site"]), lookup_tag[r["band"]]
            block = cases.setdefault(key, {"n": int(r["count"])})
            assert r["method"] not in block and block["n"] == int(r["count"])
            block[r["method"]] = float(r["value"])
        for key, scores in cases.items():
            assert len(scores) == 6
            sample = lookup.get(key)
            if not sample:
                absent.append([*key, "unsupported"])
                continue
            if sample["n"] != scores["n"] or any(
                abs(scores[k] - sample["rms"][k]) > 0.0001 for k in ("hold", "mean")
            ):
                absent.append([*key, "clock or control discrepancy"])
                continue
            rows.append([*key, scores])
    compact("comparison", {"sources": sources, "rows": rows, "excluded": absent})


if __name__ == "__main__":
    compare()
    older()
