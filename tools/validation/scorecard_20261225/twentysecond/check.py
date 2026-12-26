"""Validate the frozen candidate on six untouched windows and the prior comparisons."""

import json
from pathlib import Path
import sys
from hashlib import sha256
from fdmr_plugins import open_network as op
import extra
import fetch
from channel import REGION, targets, package, original
from modern import evaluate
import replay as r


def check(result):
    for name in ("blind", "new", "old", "weekly", "continuous", "screen"):
        trials = result[name]
        left, right = trials["control"], trials["updated"]
        a, b = left["pooled"], right["pooled"]
        if name == "screen":
            continue
        n = 0
        for day, x in left["windows"].items():
            y = right["windows"][day]
            if "excluded" in x:
                if x != y:
                    raise ValueError(day)
                continue
            n += 1
            for key, s in x["scores"].items():
                t = y["scores"][key]
                if (s["n"], s["observed"]) != (t["n"], t["observed"]):
                    raise ValueError("unmatched observations")
        if name in ("blind", "new", "old") and n < 4:
            raise ValueError("coverage")
        for k in ("wax", "share_pp"):
            if b[k]["rmse"] >= a[k]["rmse"]:
                raise ValueError(name + " " + k)
        for k in ("morgan", "total"):
            if b[k]["rmse"] > a[k]["rmse"] * 1.05:
                raise ValueError(name + " " + k)
        for k in ("wax_m", "morgan_m"):
            if k in a and b[k]["rmse"] > a[k]["rmse"] + 0.05:
                raise ValueError(name + " " + k)


def run(previous, folder, archive):
    _, built = op.load(REGION, "tidal")
    if package(targets(previous)) != built:
        raise ValueError("published geometry differs")
    if any(
        c["sections"] != old["sections"]
        for c, old in zip(
            op.sections_at(built, r.stamp("2011-05-01"))["channels"],
            json.loads(original())["channels"],
            strict=True,
        )
    ):
        raise ValueError("changed early geometry")
    new = {str(d): r.season(folder, str(d)) for d in extra.BLOCKS}
    blind = {str(d): r.season(folder, str(d)) for d in extra.BLIND}
    old = {str(d): r.season(previous, str(d)) for d in fetch.BLOCKS if d.year >= 2025}
    screen = {
        str(d): r.season(previous, str(d)) for d in fetch.BLOCKS if d.year == 2024
    }
    december = {
        d: r.december(archive, d) for d in ("2026-12-05", "2026-12-12", "2026-12-19")
    }
    x = december["2026-12-12"]
    full = {"continuous": (*x[:3], r.stamp("2026-12-05"), x[4], r.stamp("2026-12-26"))}
    result = {
        "hashes": {
            key: sha256((folder / (key + ".json")).read_bytes()).hexdigest()
            for key, _ in extra.urls()
        }
    }
    for k, group in (
        ("blind", blind),
        ("weekly", december),
        ("continuous", full),
        ("old", old),
        ("new", new),
        ("screen", screen),
    ):
        result[k] = {}
        for name in ("control", "updated"):
            scores = evaluate(group, None, 0, built if name == "updated" else None)
            result[k][name] = scores
            print(
                k,
                name,
                [round(s["rmse"], 3) for s in scores["pooled"].values()],
                flush=True,
            )
    return result


if __name__ == "__main__":
    previous, folder, archive, out = map(Path, sys.argv[1:])
    result = run(previous, folder, archive)
    out.write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n",
        encoding="utf8",
        newline="\n",
    )
    check(result)
    print("Modern checks passed")
