"""Verify unchanged clocks and matched meteorological comparisons."""

import math
from statistics import fmean

from point_stats import OLD, load, sample

LOCK = load(OLD / "aircells.json")
FIELDS = ("old", "raw", "site", "regional", "advection", "difference", "pair")


def summarize(folder, name, candidates):
    raw = load(folder / (name + ".json"))
    assert raw.keys() == LOCK.keys()
    output = {}
    for width in ("1800", "900"):
        methods = (*FIELDS, *candidates)
        rows = {}
        stations = {k: [[] for x in range(4)] for k in methods}
        counts = [0] * 4
        days = 0
        for day, entry in raw.items():
            frozen = LOCK[day]
            assert all(entry[k] == frozen[k] for k in ("times", "issue", "source"))
            assert len(bytes.fromhex(entry["prediction"])) == 32
            obs = entry["match"][width]
            ref = frozen["match"][width]
            assert obs.keys() == ref.keys()
            rows[day] = {}
            for band in ("days", "bands"):
                assert obs[band].keys() == ref[band].keys()
                for key, record in obs[band].items():
                    earlier = ref[band][key]
                    assert set(record) == set(methods)
                    assert all(record[k] == v for k, v in earlier.items())
                    if band == "days":
                        assert (
                            abs(
                                record["pair"]
                                - 0.5 * (record["regional"] + record["difference"])
                            )
                            < 1e-10
                        )
                        assert all(math.isfinite(x) for x in record.values())
                        days += 1
                        continue
                    rows[day][key] = {}
                    for k in methods:
                        scores = []
                        for j, (n, v) in enumerate(record[k]):
                            nr, r = record["old"][j]
                            assert nr == n and (r is None) == (v is None)
                            if v is not None:
                                assert math.isfinite(v) and v >= 0
                                scores.append(v)
                                if key == "all":
                                    stations[k][j].append(v)
                                    if k == "old":
                                        counts[j] += n
                        rows[day][key][k] = fmean(scores)
            rows[day]["daily"] = {
                k: math.sqrt(fmean(v[k] ** 2 for v in obs["days"].values()))
                for k in methods
            }
        scores = {
            k: avg([row[k] for row in rows.values()]) for k in next(iter(rows.values()))
        }
        checks = {}
        for k in candidates:
            tests = {}
            for band in ("all", "late", "daily"):
                trial = [entry[band] for entry in rows.values()]
                delta = {
                    ctrl: [r[k] - r[ctrl] for r in trial]
                    for ctrl in ("regional", "pair")
                }
                worst = max(
                    fmean(values[:i] + values[i + 1 :])
                    for values in delta.values()
                    for i in range(7)
                )
                wins = sum(r[k] < min(r["regional"], r["pair"]) for r in trial)
                tests[band] = {
                    "wins": wins,
                    "omit": worst,
                    "paired": {key: sample(d) for key, d in delta.items()},
                    "passes": wins >= 5
                    and worst < 0
                    and scores[band][k]
                    < min(scores[band]["regional"], scores[band]["pair"]),
                }
            checks[k] = tests
        output[width] = {
            "days": days,
            "matches": counts,
            "by_station": {
                k: [fmean(x) if x else None for x in rows]
                for k, rows in stations.items()
            },
            "scores": scores,
            "launch": rows,
            "tests": checks,
        }
    output["passes"] = {
        k: all(v["passes"] for r in output.values() for v in r["tests"][k].values())
        for k in candidates
    }
    return output


def avg(rows):
    return {k: fmean(x[k] for x in rows) for k in rows[0]}
