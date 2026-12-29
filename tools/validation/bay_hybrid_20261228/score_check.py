"""Rebuild each salinity score from dated series and immutable gauge masks.

Needs the private comparison packages and restored secondary array cache.
No simulation settings or data are changed by this consistency audit.
"""

from unittest.mock import patch

from paired_review import ts, HERE, get, CASES, truth, read, save, TARGET


def compare(x, y, key=""):
    if isinstance(y, dict):
        assert set(x) == set(y), (key, set(x) ^ set(y))
        for k, v in y.items():
            compare(x[k], v, key + "/" + k)
    elif isinstance(y, list):
        for a, b in zip(x, y, strict=True):
            compare(a, b, key)
    elif isinstance(y, float):
        assert abs(x - y) <= 1.0e-9 + abs(y) * 1.0e-12, (key, x, y)
    else:
        assert x == y, (key, x, y)


def audit():
    groups = {}
    variants = set()
    for path in sorted(HERE.glob("*-scores.json")):
        scores = read(path)
        if "whole" not in scores.get("aug19", {}):
            continue
        label = path.name.removesuffix("-scores.json")
        arms = [
            a
            for a in scores["aug19"]["whole"]["OH4"]
            if a not in {"n", "eligible", "withheld", "hold", "prior"}
        ]
        print(label, len(arms), flush=True)
        variants.update(arms)
        with patch.object(ts, "get", get), patch.object(ts, "TARGET", TARGET):
            for c in CASES:
                rows = ts.evaluate(c, arms)[0]
                compare(scores[c], rows, c)
                assert len(rows) == 7 and all(len(v) == 43 for v in rows.values())
                assert (
                    sum(
                        v["eligible"] and bool(v["hold"])
                        for v in rows["whole"].values()
                    )
                    <= 43
                )
        paired = read(HERE / (label + "-paired.json"))
        replay = truth(arms)
        compare(paired, replay, label)
        assert len(replay["inputs"]) == 53
        groups[label] = arms
    save(
        "score-check.json",
        dict(
            groups=groups,
            variants=len(variants),
            cases=CASES,
            horizons=list(ts.BANDS),
            sensors=43,
            archive_inputs=53,
        ),
    )
    print(len(groups), len(variants))


if __name__ == "__main__":
    audit()
