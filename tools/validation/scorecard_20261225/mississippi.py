"""C150 follow-up. Five measured discharges, three measured stages and the live network."""

from __future__ import annotations

import collections
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from support import DATA, ROOT, records, save, stamp, stats, utc

RIVERS = ("07374000", "07374525", "07381490", "07381590", "07381600")
STAGES = ("8760922", "8761724", "8761927")
DAY = 86400
START, END = stamp("2026-12-11"), stamp("2026-12-25")


def load_window(t0, t1):
    series, coverage = {}, {}
    for sid in RIVERS + STAGES:
        river = sid in RIVERS
        kind = (
            ("usgs", "discharge", "m3/s")
            if river
            else ("noaa-tides", "water_level", "m")
        )
        pts = records(kind[0], sid, kind[1], t0, t1, kind[2])
        step = 900 if river else 360
        gaps = np.diff([t0 - step] + [t for t, _, _ in pts] + [t1])
        coverage[sid] = dict(
            samples=len(pts),
            unit=kind[2],
            source=kind[0],
            parameter=kind[1],
            flags=dict(collections.Counter(str(p[2]) for p in pts)),
            last_utc=utc(pts[-1][0]) if pts else None,
            max_missing_min=max(0, int(gaps.max() - step) // 60),
            fraction=len(pts) * step / (t1 - t0),
        )
        series[sid] = {t: x for t, x, _ in pts}
    return series, coverage


def summarize(series):
    shared = sorted(set.intersection(*(set(series[k]) for k in RIVERS)))
    if not shared:
        return {"paired": 0}
    br, bc, sim, wax, morgan = np.array(
        [[series[k][t] for t in shared] for k in RIVERS]
    )
    if min((br + sim).sum(), sim.sum()) <= 0:
        raise ValueError("no downstream discharge")
    return dict(
        paired=len(shared),
        means_m3s=dict(zip(RIVERS, [v.mean() for v in (br, bc, sim, wax, morgan)])),
        split_proxy_pct=100 * sim.sum() / (br + sim).sum(),
        outlet_excess_pct=100 * ((wax + morgan).sum() / sim.sum() - 1),
        mainstem_change_pct=100 * (bc.sum() / br.sum() - 1),
    )


def lag_test():
    # Select only on the earlier week. Score daily means so tide phase is not
    # mistaken for a flood travel time. Require paired coverage on each day.
    q, _ = load_window(START - 8 * DAY, END)

    def score(start, end, delay):
        upstream, downstream, days = [], [], []
        for day in range(start, end, DAY):
            pairs = [
                (q[RIVERS[2]].get(t - delay), q[RIVERS[3]].get(t), q[RIVERS[4]].get(t))
                for t in range(day, day + DAY, 900)
            ]
            valid = [row for row in pairs if None not in row]
            if len(valid) < 72:
                continue
            a, b, c = np.mean(valid, axis=0)
            upstream.append(a)
            downstream.append(b + c)
            days.append(utc(day)[:10])
        return dict(stats(downstream, upstream), dates=days)

    training = {hr: score(START - 5 * DAY, START, hr * 3600) for hr in range(0, 73, 6)}
    valid = [hr for hr, res in training.items() if res["n"] == 5]
    if not valid:
        return {"status": "no_complete_training_window"}
    best = min(valid, key=lambda h: training[h]["rmse"])
    return dict(
        fit_hours=best,
        earlier_rmse={hr: training[hr]["rmse"] for hr in valid},
        zero_delay=score(START, END, 0),
        earlier_fit=score(START, END, best * 3600),
    )


def flood():
    daily, approved = {}, {}
    for sid in RIVERS:
        data = json.loads((DATA / "usgs" / (sid + ".json")).read_bytes())
        daily[sid] = {}
        for f in data["features"]:
            row = f["properties"]
            if (
                row["parameter_code"],
                row["statistic_id"],
                row["monitoring_location_id"],
                row["unit_of_measure"],
            ) != ("00060", "00003", "USGS-" + sid, "ft^3/s"):
                raise ValueError("wrong daily series")
            if row["approval_status"] != "Approved" or row["value"] is None:
                continue
            t = row["time"]
            if t in daily[sid]:
                raise ValueError("duplicate gauge day")
            daily[sid][t] = float(row["value"]) * 0.028316846592
        approved[sid] = len(daily[sid])
    # Keep event-specific flow changes separate. Morganza diverted water
    # below Simmesport, upstream of Baton Rouge. No conservation inference.
    return dict(
        approved_days=approved,
        may={
            k: summarize(
                {s: {t: x for t, x in daily[s].items() if a <= t < b} for s in RIVERS}
            )
            for k, a, b in (
                ("early", "2011-05-01", "2011-05-14"),
                ("late", "2011-05-14", "2011-06-01"),
            )
        },
        peaks={s: max((v, k) for k, v in daily[s].items()) for s in RIVERS if daily[s]},
    )


def sections(sid):
    # Older, independent ADCP visits. Treat repeated transects on a single
    # date as one measurement. Discharge in the scoring period is excluded.
    visits = collections.defaultdict(list)
    for feature in json.loads((DATA / "more" / f"section{sid}.json").read_bytes())[
        "features"
    ]:
        p = feature["properties"]
        if (
            p.get("channel_measurement_type") != "adcp"
            or not "2015" <= p["time"] < "2026"
        ):
            continue
        if not p.get("channel_area") or not p.get("channel_width"):
            continue
        if (p["channel_width_unit"], p["channel_area_unit"]) != ("ft", "ft^2"):
            raise ValueError("section units")
        w = float(p["channel_width"]) * 0.3048
        a = float(p["channel_area"]) * 0.3048**2
        if w > 0 and a > 0:
            visits[p["time"][:10]].append((w, a / w))
    if len(visits) < 20:
        raise ValueError("too few section measurements")
    width, depth = np.median([np.median(v, axis=0) for v in visits.values()], axis=0)
    return dict(visits=len(visits), width_m=width, depth_m=depth)


def rescale(section, width_m, depth_m, fraction):
    # Preserve the regional normalized section shape. Constrain its area
    # and waterline width at a nominal +1 m stage then taper to the old
    # bathymetry at both ends of the arm. This is a sensitivity experiment.
    z, w, p = map(np.asarray, section)
    h = np.r_[z[z < 1.0], 1.0]
    width = np.interp(1.0, z, w)
    depth = np.trapezoid(np.interp(h, z, w), h) / width
    sw = 1 + fraction * (width_m / width - 1)
    sh = 1 + fraction * (depth_m / depth - 1)
    zn = 1 + (z - 1) * sh
    wn = w * sw
    pn = wn[0] + np.r_[0, np.cumsum(np.hypot(np.diff(wn), 2 * np.diff(zn)))]
    return (zn.tolist(), wn.tolist(), pn.tolist())


def network(
    spin=2,
    adjust=False,
    start=START,
    end=END,
    region=ROOT / "regions/mississippi-atchafalaya",
    shape_weight=None,
):
    from fdmr_plugins import open_network

    def forcing(src, sid, q, start, end):
        if q not in ("discharge", "water_level"):
            return []
        return [
            (t, x)
            for t, x, _ in records(
                src, sid, q, start, end, "m" if q == "water_level" else "m3/s"
            )
        ]

    run = open_network.drive(
        region,
        "tidal",
        forcing,
        start - spin * DAY,
        ((end - start) // DAY + spin) * 288,
    )
    if adjust:
        for sid, pair in (
            ("07381590", ("wax-lake-outlet", "wax-to-bay")),
            ("07381600", ("lower-atch-mc", "mc-to-bay")),
        ):
            measured = sections(sid)
            for leg, name in enumerate(pair):
                i = run.net.channel_ids.index(name)
                ss = run.net.channels[i][4]
                for j, sec in enumerate(ss):
                    fraction = abs(leg - j / (len(ss) - 1))
                    if shape_weight is not None:
                        fraction = shape_weight(fraction)
                    ss[j] = rescale(
                        sec, measured["width_m"], measured["depth_m"], fraction
                    )
    result = open_network.simulate(run, every=3)
    outputs = {}
    q, _ = load_window(start, end)
    for site, chan in zip(
        ("07374525", "07381590", "07381600"),
        ("ms-nola-bc", "wax-lake-outlet", "lower-atch-mc"),
    ):
        j = run.net.channel_ids.index(chan)
        times = result["times"]
        flow = result["end_q"][:, j, 1]
        pairs = [(q[site][t], x) for t, x in zip(times, flow) if t in q[site]]
        if len(pairs) < 100:
            raise ValueError("insufficient matched timestamps")
        outputs[site] = stats(*zip(*pairs))
    if run.gates:
        outputs["largest_gate_flow_m3s"] = float(np.max(np.abs(result["gate_q"])))
    else:
        i = run.net.channel_ids.index("bc-pontchartrain")
        outputs["mean_diversion_m3s"] = float(
            result["end_q"][times >= start, i, 0].mean()
        )
    return outputs


def main():
    q, coverage = load_window(START, END)
    paired = summarize(q)
    report = dict(
        start=utc(START),
        exclusive_end=utc(END),
        coverage=coverage,
        paired=paired,
        coverage_pass=bool(
            all(0.90 <= v["fraction"] <= 1 for v in coverage.values())
            and paired["paired"] >= 0.8 * 14 * 96
        ),
        daily_lag_check=lag_test(),
        event_2011=flood(),
    )
    print("data", paired, report["daily_lag_check"].get("fit_hours"), flush=True)
    report["survey"] = {s: sections(s) for s in RIVERS[-2:]}
    reference = "a7d7deafc085d00ae626e831176a8cc961ec7a6d"
    with tempfile.TemporaryDirectory() as work:
        for name in ("tidal.json", "tidal.toml"):
            path = f"{reference}:regions/mississippi-atchafalaya/{name}"
            (Path(work) / name).write_bytes(
                subprocess.check_output(["git", "show", path], cwd=ROOT)
            )
        report["ungated"] = network(region=Path(work))
        report["baseline"] = reference
    for key, spin, adjust in [
        ("gate", 2, False),
        ("warm", 8, False),
        ("surveyed", 8, True),
    ]:
        report[key] = network(spin, adjust)
        print(
            key,
            [round(x["rmse"]) for x in report[key].values() if isinstance(x, dict)],
            flush=True,
        )
    save("mississippi", report)


if __name__ == "__main__":
    main()
