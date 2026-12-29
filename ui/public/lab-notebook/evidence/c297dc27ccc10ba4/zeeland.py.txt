"""C147E. Preserve missed-closure control, test boundary wiring and issued forecast."""

import json

import numpy as np
from fdmr_adapters import rws
from fdmr_plugins import open_network
from fdmr_plugins.open_network.rules import SurgeBarrier
from stage import interpolate
from support import DATA, ROOT, records, save, stamp, stats, utc

EXTERIOR = "oosterschelde.roompotsluis.buiten"
INTERIOR = ["oosterschelde.roompotsluis.binnen", "stavenisse", "marollegat"]
GATE = "oosterscheldekering"
# Stormvloedrapport SR101, section 6.2. 10:11 CET issue, 21:50 CET crest.
WARNING = {
    "issued_s": stamp("2023-12-21T09:11"),
    "peak_s": stamp("2023-12-21T20:50"),
    "level_m": 3.20,
}


def run(period, mode, *, feedback=None):
    pia = period == "pia"
    start, score, end = map(
        stamp,
        ("2023-12-20", "2023-12-21", "2023-12-23T12")
        if pia
        else ("2026-11-22", "2026-11-24", "2026-12-08"),
    )
    root = ROOT / "regions/rhine-meuse"
    dt = int(open_network.load(root, "tidal")[0]["network"]["dt_s"])
    missing = set()

    def points(site, q):
        if pia:
            f = DATA / "more" / f"pia_{site}_meting.json"
            if not f.exists():
                return []
            return [
                (v.t, v.value)
                for v in rws.parse(
                    json.loads(f.read_bytes()), 0.01 if q == "water_level" else 1.0
                )
            ]
        return [
            (t, v)
            for t, v, _ in records(
                "rws",
                site,
                q,
                start - 86400,
                end + 3600,
                "m" if q == "water_level" else "m3/s",
            )
        ]

    def forcing(src, site, q, t0, t1):
        if q not in ("discharge", "water_level"):
            return []
        a = points(site, q)
        if not a:
            missing.add(site)
            if site == EXTERIOR:
                raise ValueError("no boundary")
            # C147E fallbacks on hydraulically remote branches.
            a = points("hoekvanholland", q) if q == "water_level" else [(start, 35.0)]
        times = np.arange(t0, t1 + dt, dt)
        return list(zip(times, np.interp(times, *np.array(a).T)))

    d = open_network.drive(root, "tidal", forcing, start, (end - start) // dt)
    idx = next(i for i, g in enumerate(d.gates) if g.id == GATE)
    gate = d.gates[idx]
    if mode == "legacy":
        d.gate_stages = {}
    elif mode == "warning":
        gate.rule = SurgeBarrier(
            dict(
                gate.cfg,
                peak_warnings=[WARNING],
                warning_level_m=3.0,
                warning_lead_s=10800,
            )
        )
    elif mode == "open":
        gate.rule = SurgeBarrier(dict(gate.cfg, close_at=[]))
    if feedback is not None:
        gate.rule = feedback(gate.rule, points)
    sim = open_network.simulate(d)
    t = sim["times"]
    m = t >= score
    closed = np.array(sim["gates"][GATE])[:, -1] == 0
    result = {
        "triggers": d.gate_stages,
        "fallbacks": sorted(missing),
        "closures": gate.rule.closings,
        "first_closed": utc(t[closed][0]) if closed.any() else None,
        "last_closed": utc(t[closed][-1]) if closed.any() else None,
        "closed_steps": int(closed.sum()),
        "max_abs_q_closed": np.max(np.abs(sim["gate_q"][closed, idx]), initial=0.0),
        "peak_outside": max(
            v for ts, v in points(EXTERIOR, "water_level") if score <= ts <= end
        ),
    }
    for site in INTERIOR if feedback is None else INTERIOR[1:]:
        obs = interpolate(points(site, "water_level"), t[m])
        mod = sim["stations"][site][m]
        result[site] = dict(
            stats(obs, mod),
            observed_peak=np.nanmax(obs),
            modeled_peak=np.max(mod[np.isfinite(obs)]),
        )
    return result


if __name__ == "__main__":
    results = {}
    for period in ("pia", "ordinary"):
        for mode in (
            ("legacy", "open", "stage", "warning")
            if period == "pia"
            else ("legacy", "stage")
        ):
            x = results[period + "_" + mode] = run(period, mode)
            print(
                period,
                mode,
                x["first_closed"],
                x["max_abs_q_closed"],
                [round(x[k]["rmse"], 4) for k in INTERIOR],
                flush=True,
            )
    save("zeeland", results)
