"""Signed weather departures and thermometer changes on common held measurements."""

import statistics as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from point_stats import CLUSTERS, GROUPS, OLD, PRIOR, close, load, read

AIR = load(OLD / "aircells.json")
METHODS = ("old", "regional", "difference", "pair")


def field(row, k):
    return 0.5 * (row["regional"] + row["difference"]) if k == "pair" else row[k]


def prepare(src, width, group):
    data = {}
    for d, issue in src["issues"].items():
        assert AIR[d]["issue"] == issue["issue"]
        met = AIR[d]["match"][width]["days"]
        sites = []
        for name, clocks in issue["sites"].items():
            if name.removeprefix("cdec:") not in GROUPS[group]["sites"]:
                continue
            for h, r in clocks.items():
                old = PRIOR["issues"][d]["sites"][name][h]["band"]["changes"]
                assert sum(v[0] for v in r["days"].values()) == old[0]
                assert (
                    abs(r["rmse"][0] - old[4]) < 1e-8
                    and abs(r["rmse"][3] - old[6]) < 1e-8
                )
                for t, v in r["days"].items():
                    assert (
                        len(v) == 6
                        and v[0] >= v[1]
                        and 1 <= v[1] <= 24
                        and 2 <= int(t) <= 14
                    )
                    assert abs(v[5] - 0.5 * (v[3] + v[4])) < 1e-9
            sites.append(clocks["0"]["days"])
        for j in range(2, 15):
            a, b = str(j - 1), str(j)
            rows = [item[b] for item in sites if b in item and item[b][1] >= 12]
            if a not in met or b not in met or len(rows) < 2:
                continue
            event = {}
            for i, k in enumerate(METHODS, 2):
                u = field(met[b], k)
                v = field(met[a], k)
                errs = [r[i] for r in rows]
                w = st.fmean(errs)
                event[k] = (w, u, v, u - v, st.pvariance(errs))
            data[d, j] = (event, len(rows))
    return data


def evaluate(rows):
    centered = [[] for _ in range(4)]
    for d in sorted({j for j, _ in rows}):
        rel = [v for (q, _), v in rows.items() if q == d]
        for k, col in enumerate(zip(*rel, strict=True)):
            if k < 4:
                base = st.fmean(col)
                centered[k].extend(a - base for a in col)
    mean = st.fmean(v[0] ** 2 for v in rows.values())
    across = st.fmean(v[-1] for v in rows.values())
    return {
        "rms_change": mean**0.5,
        "common": mean / (mean + across),
        "correlation": [st.correlation(centered[0], x) for x in centered[1:]],
    }


def inspect(folder):
    src = read(folder, "changeair")
    out = {}
    for width in ("1800", "900"):
        layer = out[width] = {}
        for g in CLUSTERS:
            base = prepare(src, width, g)
            dates = sorted({d for d, j in base})
            assert len(dates) == 7
            lst = layer[g] = {
                "n": len(base),
                "reports": sum(v[1] for v in base.values()),
                "methods": {},
            }
            for k in METHODS:
                subset = {key: item[0][k] for key, item in base.items()}
                whole = evaluate(subset)
                omit = [
                    evaluate({y: x for y, x in subset.items() if y[0] != d})[
                        "correlation"
                    ]
                    for d in dates
                ]
                whole["ranges"] = [[min(c), max(c)] for c in zip(*omit, strict=True)]
                whole["dates"] = {
                    d: evaluate({y: x for y, x in subset.items() if y[0] == d})
                    for d in dates
                }
                for first in (True, False):
                    rows = {a: v for a, v in subset.items() if (a[1] <= 7) == first}
                    whole["early" if first else "late"] = dict(
                        evaluate(rows), n=len(rows)
                    )
                lst["methods"][k] = whole
    return out


if __name__ == "__main__":
    close("changeair", inspect)
