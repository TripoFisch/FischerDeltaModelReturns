"""Compare release alternatives through an unchanged 2018–22 downstream path."""

import sys

import numpy as np
import route_inputs as source
from lateral_route import lower

from forecast_orders import WAVE, day_fields, delay
from issued_orders import GROUP, LINK, OPEN
from measure_orders import GAGES
from orders_source import PREVIOUS, PRIOR, read, save
from score_orders import CASES, collect, point
from state_orders import metrics
from stress_orders import additional


def weather(data):
    paths = {}
    for k, group in LINK.items():
        with np.load(PRIOR / (group + ".npz")) as old:
            q = old["motion-winter-capped"]
        for i, d in enumerate(GROUP[k]):
            if d not in source.rain_dates(group) or not np.isfinite(q[i]).all():
                continue
            p = data[k, d]
            if (
                not np.isfinite(p["y"]["KWK20"]).all()
                or not np.isfinite(p["x"]["recent"]["KWK20"][-7:]).all()
            ):
                continue
            paths[k, d] = q[i]
    return paths


def prepare(x):
    h = np.full((14, 11), np.nan)
    now = np.full(11, np.nan)
    for i, key in enumerate(GAGES[1:]):
        h[:, 5 + i] = x["recent"][key]
        now[5 + i] = x["latest"][key]
    return h, now


def route(values, h, x, fit):
    if (
        not np.isfinite(values).all()
        or not np.isfinite(h[-7:, 5:7]).all()
        or not np.isfinite(x[5:7]).all()
    ):
        return np.full((14, 3), np.nan)
    return lower(values, h, x, fit, "capped")[0]


def prior_path(data):
    r = read("lag-fit", PREVIOUS)
    r["winter"] = read("winter-fit", PREVIOUS)
    return r


def refs(row):
    return {
        name: np.stack([row["q"][k][name] for k in GAGES[1:]], axis=-1)
        for name in ("hold", "day", "mean", "median", "det")
    }


def old_weather(data, fit):
    records = {}
    # Keep the same weather-supported dates as the earlier release diagnostic.
    for (k, d), control in weather(data).items():
        p = data[k, d]
        x = p["x"]
        h, now = prepare(x)
        fixed = x["latest"]["KWK20"]
        arr = route(control[:, 0], h, now, fit)
        assert np.allclose(arr, control)
        paths = {**refs(p), "previous": control}
        for name, q in p["q"]["KWK20"].items():
            for suffix, frac in (("instant", 0.0), ("wave", WAVE), ("late", 1.0)):
                if name == "hold":
                    continue
                new = np.maximum(0, control[:, 0] + delay(q - fixed, frac))
                paths[name + "_" + suffix] = route(new, h, now, fit)
        # A labelled diagnostic only. Future observations never influence
        # an actual prediction, choice, or data availability decision above.
        for suffix, frac in (("instant", 0.0), ("wave", WAVE), ("late", 1.0)):
            new = np.maximum(0, control[:, 0] + delay(p["y"]["KWK20"] - fixed, frac))
            paths["observed_diagnostic_" + suffix] = route(new, h, now, fit)
        target = np.stack([p["y"][g] for g in GAGES[1:]], axis=1)
        records[k, d] = (target, paths)
    return records


def shared(data, fit, picks):
    records = {}
    for (k, d), p in data.items():
        f = day_fields(k, d)
        local = f["hefs"][:, 2:7].sum(1).mean(1)
        x = p["x"]
        h, now = prepare(x)
        fixed = x["latest"]["KWK20"]
        paths = refs(p)
        native = route(paths["mean"][:, 0], h, now, fit)
        paths["native_routed"] = native
        for name in ("hold", "risk_mean", *picks.values()):
            values = p["q"]["KWK20"][name]
            adjusted = np.maximum(0, local + fixed + delay(values - fixed, WAVE))
            new = route(adjusted, h, now, fit)
            paths[name + "_routed"] = new
            paths[name + "_increment"] = np.maximum(0, paths["mean"] + new - native)
        y = np.stack([p["y"][g] for g in GAGES[1:]], axis=1)
        records[k, d] = (y, paths)
    return records


def evaluate(records, fit, compact=False, factor=1.0):
    if not records:
        return {}
    y = factor * np.stack([p[0] for p in records.values()])
    peers = next(iter(records.values()))[1]
    forecasts = {
        name: np.stack([p[1][name] for p in records.values()]) for name in peers
    }
    out = {}
    for name, a in forecasts.items():
        err = a - y
        summary = {
            "all": metrics(err),
            "week2": metrics(err[:, 7:]),
            "day14": metrics(err[:, 13:]),
        }
        if not compact:
            summary["stations"] = {
                key: point(y[:, :, i], a[:, :, i], fit["downstream"][i])
                for i, key in enumerate(GAGES[1:])
            }
            common = {}
            for ext in ("mean", "det"):
                ok = np.isfinite(a) & np.isfinite(y) & np.isfinite(forecasts[ext])
                common[ext] = {
                    "candidate": metrics(err[ok]),
                    "provider": metrics((forecasts[ext] - y)[ok]),
                }
            summary["matched"] = common
        out[name] = summary
    return {"issues": [d for k, d in records], "scores": out}


def display(label, summary, picked):
    if not summary:
        return
    print(label, summary["issues"])
    for k, v in summary["scores"].items():
        if k in picked or k in (
            "hold",
            "day",
            "previous",
            "mean",
            "median",
            "det",
            "native_routed",
            "observed_diagnostic_instant",
            "observed_diagnostic_wave",
        ):
            print(
                k,
                *(
                    round(v[j]["rmse"], 2) if v[j] else None
                    for j in ("all", "week2", "day14")
                ),
            )


def run(phase):
    fit = read("fit")
    picks = {k: v["method"] for k, v in read("choices").items()}
    picks["readiness"] = read("ready")["method"]
    if phase == "development":
        groups = OPEN
    elif phase == "challenge":
        from seal_orders import check

        check()
        groups = ("new",)
    else:
        raise ValueError("Specify development or challenge")

    def starts(case):
        return additional(
            collect(groups, fit, picks["anticipation"], case), fit, picks, case
        )

    data = starts("main")
    route_fit = prior_path(data)
    if phase == "development":
        old = old_weather(data, route_fit)
        report = {}
        for subset in ("all", *groups):
            kept = {j: v for j, v in old.items() if subset == "all" or j[0] == subset}
            report[subset] = evaluate(kept, fit)
            if subset in ("all", "wet"):
                display(
                    "rain_" + subset,
                    report[subset],
                    [s + "_wave" for s in picks.values()],
                )
        save("weather", report)
    paths = shared(data, route_fit, picks)
    overall = evaluate(paths, fit)
    display(
        phase,
        overall,
        [u + v for u in picks.values() for v in ("_increment", "_routed")],
    )
    save("propagation-" + phase, overall)
    for group in groups:
        save(
            "shared-" + group,
            evaluate({j: v for j, v in paths.items() if j[0] == group}, fit),
        )
    stress = {}
    for case in CASES[1:]:
        p = shared(starts(case), route_fit, picks)
        stress[case] = evaluate(p, fit, compact=True)
    for case, factor in (("verify_plus", 1.05), ("verify_minus", 0.95)):
        stress[case] = evaluate(paths, fit, compact=True, factor=factor)
    save("route-stress-" + phase, stress)


if __name__ == "__main__":
    run(sys.argv[1])
