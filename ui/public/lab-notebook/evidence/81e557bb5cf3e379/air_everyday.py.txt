"""Evaluate a frozen finite weather pulse on original and additional dates."""

import sys
from unittest.mock import patch
import numpy as np
from daily_weather import WEEK, ORIGINS, SEEN, NEW, YEARS, receipt, archive
from air_exchange import read, put, make, sun, DAY, background
import air_response as trial
from thermal_scores import windows

MODES = ("hold", "solar", "seasonal", "decay")


def change(t, h, base, coeff, met, site):
    old = make()(h, t, coeff, base)[:, 1]
    a = np.column_stack((base[:, 0], base[:, 5], old, old))
    prior = h[h[:, 0] > t - DAY]
    if "wave" in coeff and len(prior) >= 18 and np.array_equal(base[:, 4], base[:, 5]):
        params = PARAMS["sites"][site]
        memory = params["memory"]
        anomaly = (
            met[1:6] - background(t + np.arange(1, 6) * DAY - DAY / 2) @ PARAMS["air"]
        )
        heat = [0.0]
        for d in range(1, 15):
            heat.append(
                memory * heat[-1] + (params["gain"] * anomaly[d - 1] if d <= 5 else 0.0)
            )
        anchor = prior[-1, 0]
        origin, there, *future = (
            background(np.r_[t - DAY / 2, anchor, t + sun.HOURS * 3600]) @ coeff["wave"]
        )
        initial = prior[:, 1].mean() - origin
        trend = (
            np.array(future)
            - there
            + initial * (memory ** ((t - anchor) / DAY + sun.HOURS / 24.0) - 1.0)
        )
        coupled = base[:, 2] + trend + np.interp(sun.HOURS, np.arange(15) * 24.0, heat)
        a[:, -1] = old + 0.5 * memory ** (sun.HOURS / 24.0) * (coupled - old)
    return a.reshape(14, 24, -1)


def temperatures(t, records):
    rec = records[archive.date(t)]
    assert t == rec["start"] == rec["source_issue"] + 20 * 3600
    if rec["complete"]:
        air = np.array([rec["checks"][str(h)]["air"] for h in WEEK])
        assert np.isfinite(air).all()
        return air.reshape(6, 3).mean(1)


def verify(original):
    # Compare every paired day, including unsupported stations.
    n = 0
    seen = {}
    for label in ("starts", "other"):
        for series in read("queue-" + label + ".json").values():
            for one in series["issuances"]:
                seen.setdefault(one["t"], {}).update(one["series"])
    assert set(seen) == SEEN
    for item in original:
        t = item["t"]
        assert item["series"].keys() <= seen[t].keys()
        for code, z in item["series"].items():
            ref = seen[t].pop(code)
            for a, b in zip(z["errors"], ref["errors"], strict=True):
                if b is None:
                    assert a is None
                else:
                    np.testing.assert_allclose(
                        a[1:], np.asarray(b)[[0, 1, 6]], atol=1.0e-10, rtol=0
                    )
                    n += 1
    assert not any(seen.values())
    return n


def fish(year, group, raw):
    names, groups, _, _, actual = trial.load_year(year)
    idx = {int(t): i for i, t in enumerate(sun.ISSUES)}
    rows = []
    for item in raw:
        i = idx[item["t"]]
        for site, one in item["series"].items():
            assert site in groups[group]
            for d, values in enumerate(one["errors"]):
                if values is None:
                    continue
                a = actual[i, names.index(site), d]
                assert np.isfinite(a).sum() >= 18
                t = np.nanmean(a)
                rows.append([d + 1, t, t + values[2], t + values[3]])
    x = np.array(rows)
    out = {}
    methods = MODES[2:]
    for k in ("all", "first", "second", "14"):
        lo, hi = sun.BANDS[k]
        ok = (x[:, 0] >= lo) & (x[:, 0] <= hi)
        truth = x[ok, 1]
        pred = x[ok, 2:]
        out[k] = {}
        for name, r in windows(truth, pred, methods).items():
            a, b = r["0.0"]["interval"]
            away = (abs(truth - a) > 0.5) & (abs(truth - b) > 0.5)
            out[k][name] = dict(
                raw=r["0.0"],
                away=windows(truth[away], pred[away], methods)[name]["0.0"],
            )
    return out


def leads(raw):
    rows = [
        np.array([x if x else [np.nan] * 4 for x in s["errors"]])
        for item in raw
        for s in item["series"].values()
    ]
    return {str(d + 1): trial.metrics([z[d : d + 1] for z in rows]) for d in range(14)}


def main(pilot):
    assert read("weather-choice.json") == receipt()
    used = []
    out = {}
    if pilot:
        records = {**read("air-vintages.json"), **read("air-alternate.json")}
    for year in YEARS:
        if not pilot:
            records = read(f"air-daily-{year}.json")
        for label in ("seen",) if pilot else ("new", "all"):
            days = dict(new=NEW, seen=SEEN, all=ORIGINS[year])[label]
            for group in ("rivers", "interior"):
                with (
                    patch.object(trial, "predict", change),
                    patch.object(trial, "air", temperatures),
                    patch.object(trial, "MODES", MODES),
                    patch.object(trial, "STARTS", days),
                ):
                    r = trial.grade(year, records, group)
                    raw = r.pop("issuances")
                    r["leads"] = leads(raw)
                print(label, year, group, r["complete"], r["checks"]["decay"])
                if pilot:
                    used.extend(raw)
                    continue
                if label == "all":
                    used.extend(x for x in raw if x["t"] in SEEN)
                    r["fish"] = fish(year, group, raw)
                    put(f"air-outcomes-{year}-{group}.json", raw)
                out[f"{year}-{group}-{label}"] = r
    n = verify(used)
    print("replicated", n)
    if not pilot:
        put("weather-daily.json", dict(results=out, replicated=n))


PARAMS = read("air-weights.json")
if __name__ == "__main__":
    main("pilot" in sys.argv)
