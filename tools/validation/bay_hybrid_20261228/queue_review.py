"""Describe misses without deleting them from the comparison."""

import numpy as np

from air_exchange import read, put
from air_queue import METHODS
from noaa_air import archive


def by_start(v, site=None, day=None):
    rows = {}
    for one in v["issuances"]:
        series = []
        for s, z in one["series"].items():
            if site and site != s:
                continue
            for j, record in enumerate(z["errors"], 1):
                if record and (day is None or j == day):
                    series.append(record)
        if not series:
            continue
        y = np.array(series)
        rows[archive.date(one["t"])] = (len(y), np.sum(y * y, axis=0), y.mean(axis=0))
    if not rows:
        return
    n = sum(r[0] for r in rows.values())
    total = sum(r[1] for r in rows.values())
    err = np.sqrt(total / n)
    details = {}
    for j, key in enumerate(METHODS[2:], 2):
        cases = {}
        for start, (n1, ss, bias) in rows.items():
            change = ss[j] - ss[1]
            other = np.sqrt((total - ss) / (n - n1)) if n > n1 else None
            cases[start] = dict(
                n=n1,
                change=change,
                bias=[bias[1], bias[j]],
                without=(other[j] - other[1] if n > n1 else None),
            )
        details[key] = dict(
            n=n,
            base=err[1],
            rmse=err[j],
            wins=sum(x["change"] < 0 for x in cases.values()),
            loss=sum(x["change"] > 0 for x in cases.values()),
            worst=max(cases, key=lambda k: cases[k]["change"]),
            best=min(cases, key=lambda k: cases[k]["change"]),
            cases=cases,
        )
        if day is None and site is None:
            assert abs(err[j] - v["stats"]["whole"][key]["rmse"]) < 1e-11
    return details


def review():
    out = {}
    for calendar in ("starts", "other"):
        data = read("queue-" + calendar + ".json")
        series = out[calendar] = {}
        for k, v in data.items():
            item = dict(
                whole=by_start(v),
                days={d: by_start(v, day=d) for d in range(1, 15)},
                sites={s: by_start(v, site=s) for s in v["sites"]},
            )
            series[k] = item
            if k.startswith("2026"):
                e = item["days"][14] if k.endswith("rivers") else item["sites"]["OH4"]
                s = e["half5"]
                print(
                    k,
                    calendar,
                    s["n"],
                    s["base"],
                    s["rmse"],
                    s["worst"],
                    s["cases"][s["worst"]],
                )
        for key in METHODS[2:]:
            n = sum(
                v["checks"][key]["safe"]
                for k, v in data.items()
                if not k.startswith("event")
            )
            print(
                calendar,
                key,
                n,
                [
                    k
                    for k, v in data.items()
                    if not k.startswith("event") and not v["checks"][key]["safe"]
                ],
            )
    put("queue-audit.json", out)


if __name__ == "__main__":
    review()
