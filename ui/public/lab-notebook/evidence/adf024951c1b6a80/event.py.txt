"""Independent Atchafalaya daily checks extending the May flood through June."""

import json
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
from fdmr_plugins import open_network as op
import spillway
from spillway import DAY, CDT, START, local, stamp, utc
import replay as r
from channel import shape, targets, REGION, revised
from sections import ARMS, DATA, rows
from fdmr_plugins.open_network.diversion import series, route, CFS

HERE = Path(__file__).resolve().parent
END = local("06-30")
NODE = "morganza-in"
PATH = REGION / "morganza_2011.csv"


def inputs(folder):
    q, _ = spillway.load()
    tide = q[r.SEA]
    for day in ("20110520", "20110618"):
        document = json.loads((folder / f"{day}-{r.SEA}.json").read_bytes())
        if document["metadata"]["id"] != r.SEA:
            raise ValueError(day)
        for x in document["data"]:
            if x["q"] != "v" or not x["v"]:
                raise ValueError(day)
            t = stamp(x["t"])
            h = float(x["v"]) + 0.15
            if tide.setdefault(t, h) != h:
                raise ValueError(t)
    if (
        not np.all(np.diff(sorted(tide)) == 360)
        or max(tide) < END
        or max(q[r.IN]) < END
    ):
        raise ValueError("boundary gap")
    obs = {sid: {} for sid in ARMS}
    estimates = set()
    for sid in ARMS:
        for x in rows(DATA / "usgs" / f"{sid}.json", sid):
            if (x["statistic_id"], x["unit_of_measure"], x["parameter_code"]) != (
                "00003",
                "ft^3/s",
                "00060",
            ):
                raise ValueError(sid)
            if not x["value"] or x["approval_status"] != "Approved":
                continue
            d = stamp(x["time"]) + CDT
            if x["qualifier"] == ["ESTIMATED"]:
                estimates.add(d)
            elif x["qualifier"]:
                continue
            obs[sid][d] = float(x["value"]) * CFS
    return q, obs, estimates


def metrics(obs, pred, days):
    return r.readout(
        {
            k: r.samples(a, b)
            for k, a, b in zip(
                ["wax", "morgan", "total", "share_pp"],
                r.paired(obs, days, True),
                r.paired(pred, days, True),
                strict=True,
            )
        }
    )


def score(obs, estimates, out, driven, built):
    flows, peak = r.outlets(driven, built, out)
    t = out["times"]
    days = sorted(
        set(range(local("05-01"), END, DAY)).intersection(
            *(x.keys() for x in obs.values())
        )
    )
    pred = {
        k: {d: float(v[(t > d) & (t <= d + DAY)].mean()) for d in days}
        for k, v in flows.items()
    }
    keep = [d for d in days if d not in estimates]
    start = local("05-14")
    jun = local("06-01")
    report = {"residual": peak}
    for key, times in [
        ("before", [d for d in keep if d < start]),
        ("may", [d for d in keep if d < jun]),
        ("opening", [d for d in keep if start <= d < jun]),
        ("june", [d for d in keep if d >= jun]),
        ("event", [d for d in keep if d >= start]),
        ("inclusive", [d for d in days if d >= start]),
    ]:
        report[key] = metrics(obs, pred, times)
    report["daily"] = {
        utc(d)[:10]: [round(o[k][d], 2) for o in (obs, pred) for k in ARMS]
        for d in days
    }
    return report


def simulate(data, built, lag, production=False):
    q, obs, estimates = data
    cfg, _ = op.load(REGION, "tidal")
    r.isolate(cfg, built)
    if not production:
        for junction in cfg["junctions"]:
            junction.pop("diversion", None)

    def forcing(src, sid, key, t0, t1):
        if sid not in (r.SEA, r.IN):
            raise ValueError("unexpected boundary " + sid)
        return sorted((t, v) for t, v in q[sid].items() if t0 - DAY <= t <= t1 + DAY)

    with patch.object(op, "load", return_value=(cfg, built)):
        d = op.drive(REGION, "tidal", forcing, START, (END - START) // 300)
    if lag is not None and not production:
        _, rates = route(*series(PATH), np.arange(START, END + 300, 300), lag)
        d.run.inflow.append((d.net.node_ids.index(NODE), rates.tolist()))
    out = op.simulate(d)
    return score(obs, estimates, out, d, built)


def run(previous, folder):
    data = inputs(folder)
    details = {}
    for key, lag, target, w in [
        ("control", None, None, 0),
        ("direct", 0, None, 0),
        ("selected", 24, None, 0),
        ("slow", 96, None, 0),
        ("anachronistic", 24, targets(previous), 550),
    ]:
        stats = simulate(data, shape(target, w), lag)
        details[key] = stats
        print(
            key,
            [
                [round(s["rmse"], 2) for s in stats[k].values()]
                for k in ("opening", "june", "event", "may")
            ],
            flush=True,
        )
    details["modern_sensitivity"] = simulate(data, revised(targets(previous)), 24)
    details["production"] = simulate(data, op.load(REGION, "tidal")[1], 24, True)
    if details["production"] != details["selected"]:
        raise ValueError("replay forcing mismatch")
    for subset in ["opening", "event"]:
        for metric in ["morgan", "total"] + (["wax"] if subset == "event" else []):
            if (
                details["production"][subset][metric]["rmse"]
                >= details["control"][subset][metric]["rmse"]
            ):
                raise ValueError(metric)
    if (
        details["production"]["may"]["share_pp"]["rmse"]
        > details["control"]["may"]["share_pp"]["rmse"] + 1
    ):
        raise ValueError("May share")
    details["network"] = complete()
    return details


def complete():
    drivers, _ = spillway.load()
    base = {}
    simulate = op.simulate

    def replay(live):
        def reshape(cfg, built):
            if not live:
                for j in cfg["junctions"]:
                    j.pop("diversion", None)
                built.update(shape(None, 0))

        def record(d):
            q = simulate(d)
            r.outlets(d, op.load(REGION, "tidal")[1], q)
            base[live] = (q, d)
            return q

        with patch.object(op, "simulate", side_effect=record):
            spillway.run(drivers, reshape=reshape, kind="crests")

    replay(False)
    replay(True)
    (old, _), (new, d) = base[False], base[True]
    changes, rates = series(PATH)
    at = changes + DAY
    full = float(np.diff(changes) @ rates[:-1])
    steps = np.arange(changes[0] - DAY, changes[-1] + DAY * 2, 300)
    _, applied = route(changes, rates, steps, 24)
    got = float(applied.sum() * 300)
    if abs(got - full) > 0.01:
        raise ValueError("lost water")
    extra = dict(d.run.inflow)[d.net.node_ids.index(NODE)]
    q = new["end_q"]
    upstream = d.net.channel_ids.index("atch-sim-morg")
    downstream = d.net.channel_ids.index("atch-morg-basin")
    errors = dict(
        main_m3s=np.max(abs(old["end_q"][:, :10] - q[:, :10])),
        gate_m3s=np.max(abs(old["gate_q"] - new["gate_q"])),
        pre_arrival_m3s=np.max(
            abs(old["end_q"][new["times"] <= at[1]] - q[new["times"] <= at[1]])
        ),
        junction_m3s=np.max(
            abs(q[:, upstream, 1] + np.asarray(extra) - q[:, downstream, 0])
        ),
    )
    if max(errors.values()) >= 1e-6:
        raise ValueError(errors)
    return dict(
        errors=errors,
        input_m3=full,
        delivered_m3=got,
        peak_m3s=float(rates.max()),
        first_arrival=utc(int(at[1])),
    )


if __name__ == "__main__":
    previous, folder, output = map(Path, sys.argv[1:])
    output.write_text(
        json.dumps(run(previous, folder), indent=2, allow_nan=False) + "\n",
        encoding="utf8",
        newline="\n",
    )
