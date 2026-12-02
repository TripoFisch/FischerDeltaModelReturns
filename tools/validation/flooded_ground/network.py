"""Flooded ground and the Cosumnes in the Delta's network, February and
March 2024 (#125, #164, #175): our solver on DWR's historical inputs, as
DWR's network is and with what this folder adds to it, and what changes at
Benson's Ferry and downstream.

The period. DWR's historical inputs (ref:dwr2026dsm2input) run from September
2014 to December 2024, so February 2025's flood, which check.py drives the
tract through on the measured stage, is past them. A run on them stopped at
once, on a daily island diversion that held no values (29 Nov 2026). This
run is the flood of 2024 instead, the latest inside the inputs and the
nearest in size to February 2025's. Benson's Ferry rose three times: to
2.5 m on 7 February, 2.8 m on 21 February and 3.3 m on 4 March (February
2025: 3.7 m). It is before the radar's maps begin (August 2024), so the
network run is not scored against them; check.py is.

1. A run folder of DWR's historical study for 15 January to 21 March 2024,
   built as the experiments build theirs (fdmr_runner.experiment); HYDRO is
   not run.
2. Our solver from DWR's inputs through the DSM2 driver (#126), DWR's gates
   operated by DWR's rules on our own water, as each of RUNS:
   - "dwr": DWR's network as it is;
   - "ground": with each area of ground beside the network as a
     flooded-area block on its banks (regions/<id>/ground.toml,
     fdmr_plugins.tidal_network.add_ground), each bank face on its own
     node's level;
   - "river": with the Cosumnes carried from Michigan Bar, where DWR's
     inflow is measured, to node 446 as channels of our solver
     (regions/<id>/river_channels.toml, fdmr_plugins.tidal_network.add_river);
   - "river+ground": both;
   - "forks" (a diagnostic, #175): DWR's network, node 446 fed the water
     measured below the Mokelumne's forks (USGS 11336685 and 11336680,
     tidally filtered daily flow, forks_2024.json) less DWR's Mokelumne at
     node 447: the flood as it reached the Delta, not as Michigan Bar measured
     it 56 km upstream.
3. Reported for each: our level at Benson's Ferry's node against its
   measured stage (stage_ben_2024.json, `python network.py --fetch`) and,
   with the river, at McConnell against CDEC MCC (stage_mcc_2024.json); the
   ground's water (held, and in and out over its banks); and against "dwr",
   the channels whose daily net flow changed most.

On the runner (it needs DWR's DSM2 tools and inputs), from python/; see
README.md for the time and memory:

    python ../tools/validation/flooded_ground/network.py ../regions/sf-bay-delta \\
        --work /srv/fdmr-data/scratch/flooded-125 --json /tmp/network_175.json [--runs dwr river ...]
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "python"))  # this checkout's code first
sys.path.insert(0, str(HERE))

from fdmr_plugins import tidal_network  # noqa: E402
from fdmr_plugins.dsm2 import driver, study  # noqa: E402
from fdmr_plugins.dsm2.fields import interval_s as step_of  # noqa: E402
from fdmr_plugins.flooded.ground import load as load_ground  # noqa: E402
from fdmr_plugins.flooded.ground import region_pools  # noqa: E402
from fdmr_runner import experiment, river_channels  # noqa: E402

import check  # noqa: E402  (this folder's)

DAY = 86_400
START, END = "2024-01-15", "2024-03-22"  # the run, [START, END), whole PST days
INPUTS_END = "2025-01-01"  # DWR's historical inputs run to the end of 2024 (ref:dwr2026dsm2input)
STAGE = HERE / "stage_ben_2024.json"  # Benson's Ferry over the run (check.fetch)
STAGE_MCC = HERE / "stage_mcc_2024.json"  # McConnell over the run (check.fetch, station MCC)
WEIR_NODE = 257  # the Mokelumne below the Cosumnes, where Benson's Ferry stands
RUNS = ("dwr", "ground", "river", "river+ground", "forks")
FORKS = HERE / "forks_2024.json"  # below the Mokelumne's forks over the run (`--fetch`)
FORK_SITES = ("11336685", "11336680")  # N Mokelumne near Walnut Grove, S Mokelumne at New Hope Bridge
CFS = 0.0283168  # m3/s per cfs


def fetch_forks(path: Path = FORKS) -> None:
    """The forks' tidally filtered daily flow (USGS parameter 72137) over the run, cfs, into `path`."""
    import urllib.request

    out = {}
    for site in FORK_SITES:
        url = (f"https://api.waterdata.usgs.gov/ogcapi/v0/collections/daily/items?f=json&limit=1000"
               f"&monitoring_location_id=USGS-{site}&parameter_code=72137&statistic_id=00003&time={START}/{END}")
        with urllib.request.urlopen(url, timeout=120) as r:
            d = json.load(r)
        out[site] = {f["properties"]["time"][:10]: float(f["properties"]["value"]) for f in d["features"]
                     if f["properties"]["value"] not in (None, "")}
    path.write_text(json.dumps({
        "about": "Tidally filtered daily mean discharge, cfs (USGS parameter 72137, statistic 00003), of the North "
                 "Mokelumne near Walnut Grove (11336685) and the South Mokelumne at New Hope Bridge (11336680), read "
                 + datetime.now(timezone.utc).strftime("%d %b %Y") + " from the USGS water data API (ref:usgs_waterdata).",
        "daily_cfs": out}, indent=1) + "\n", encoding="utf-8")


def forks_inflow(times: np.ndarray, moke: np.ndarray) -> np.ndarray:
    """The forks' flow at each time (each day's mean at its PST middle, linear between), less the Mokelumne, m3/s."""
    d = json.loads(FORKS.read_text(encoding="utf-8"))["daily_cfs"]
    days = sorted(set(d[FORK_SITES[0]]) & set(d[FORK_SITES[1]]))
    tc = np.array([datetime.fromisoformat(k).replace(tzinfo=timezone.utc).timestamp() + 8 * 3600 + 43_200 for k in days])
    q = np.array([(d[FORK_SITES[0]][k] + d[FORK_SITES[1]][k]) * CFS for k in days])
    return np.maximum(np.interp(times, tc, q) - moke, 1.0)


def settings(region: Path) -> study.RunSettings:
    cfg = experiment.load_dsm2(region)
    surveys = cfg.get("reservoir_surveys")
    if surveys:
        from fdmr_plugins import flooded

        cfg = {**cfg, "reservoir_tables": flooded.load_surveys(region / surveys)}
    return experiment.settings_for(cfg)


def daily_net(q: np.ndarray, t0: int, dt: float) -> dict:
    """Each channel's daily mean flow (its two ends' mean), m3/s, by PST day."""
    steps = q.shape[0]
    t = t0 + dt * np.arange(1, steps + 1) - 8 * 3600
    day = np.floor(t / DAY).astype(int)
    out = {}
    for d in np.unique(day):
        sel = day == d
        if sel.sum() * dt >= 0.75 * DAY:
            out[datetime.fromtimestamp(int(d) * DAY, timezone.utc).strftime("%Y-%m-%d")] = q[sel].mean(axis=(0, 2))
    return out


def against(path: Path, times: np.ndarray, model: np.ndarray) -> dict:
    """Our level against a gauge's measured stage over the times it covers."""
    st = json.loads(path.read_text(encoding="utf-8"))["values"]
    ts, zs = np.array([v[0] for v in st], float), np.array([v[1] for v in st], float)
    sel = (times >= ts[0]) & (times <= ts[-1])
    m, o = model[sel], np.interp(times[sel], ts, zs)
    when = lambda a: datetime.fromtimestamp(int(times[sel][a.argmax()]), timezone.utc).isoformat()  # noqa: E731
    return {"bias_m": round(float(np.mean(m - o)), 3), "rmse_m": round(float(np.sqrt(np.mean((m - o) ** 2))), 3),
            "peak_model_m": round(float(m.max()), 3), "peak_model_at": when(m),
            "peak_measured_m": round(float(o.max()), 3), "peak_measured_at": when(o)}


def ground_record(e: np.ndarray, ground: list, start: int, dt: float, steps: int) -> list:
    """Each area's water: the last elements, each its breach flows then the water held."""
    areas, off = [], e.shape[1]
    times = start + dt * np.arange(1, steps + 1)
    hourly = slice(int(3600 // dt) - 1, None, int(3600 // dt))
    for name, block in reversed(ground):
        k = len(block.breaches)
        off -= k + 1
        held = e[:, off + k]
        inflow = e[:, off:off + k].sum(axis=1)
        bed = np.array(block.bed, float)
        daily = {}
        for tt, v in list(zip(times[hourly], held[hourly]))[23::24]:
            _, wet = check.flooded_cells(bed, block.dx, float(v))
            day = datetime.fromtimestamp(int(tt) - 8 * 3600 - 1, timezone.utc).strftime("%Y-%m-%d")
            daily[day] = {"volume_m3": round(float(v)), "wet_km2": round(wet.sum() * block.dx ** 2 / 1e6, 3)}
        areas.append({"name": name, "peak_m3": round(float(held.max())),
                      "peak_on": datetime.fromtimestamp(int(times[held.argmax()]), timezone.utc).isoformat(),
                      "inflow_peak_m3s": round(float(inflow.max()), 1), "outflow_peak_m3s": round(float(-inflow.min()), 1),
                      "budget_m3": round(float(held[-1] - held[0] - dt * inflow[1:].sum())), "daily": daily})
    return list(reversed(areas))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    if (sys.argv[1:] if argv is None else argv)[:1] == ["--fetch"]:
        check.fetch(START, END, STAGE)
        check.fetch(START, END, STAGE_MCC, station="MCC")
        fetch_forks()
        return 0
    ap.add_argument("region", type=Path)
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--json", type=Path, required=True)
    ap.add_argument("--runs", nargs="*", default=list(RUNS), choices=RUNS)
    ap.add_argument("--tidal-pools", type=Path, help="add these tidal pools (#163) to every run; default: dsm2.toml `tidal_pools`, if set")
    ap.add_argument("--flooded-scheme", default="semi-implicit", choices=("semi-implicit", "explicit"),
                    help="how the ground's blocks step their free surface (#174; explicit as #121 built them)")
    a = ap.parse_args(argv)
    if END >= INPUTS_END:  # study.build reads a day past the run's end too
        sys.exit(f"the run ends {END}, past DWR's historical inputs (to {INPUTS_END})")
    clock = {}
    t = time.time()
    s = settings(a.region)
    start, end = experiment.midnight(START), experiment.midnight(END)
    run_dir = a.work / "run"
    a.work.mkdir(parents=True, exist_ok=True)
    study.build(s, run_dir, start, end, [])
    # A tract is counted once (#163, #164): with tidal pools on, each is in every run as its pool, and its
    # ground area is left out of the "ground" runs (fdmr_plugins.flooded.ground.load).
    pools_file = a.tidal_pools or region_pools(a.region)
    if pools_file:
        from fdmr_plugins.dsm2 import breach
        from fdmr_runner.delta import tidal_pools

        breach.add_pools(run_dir, s.mains, tidal_pools(pools_file, a.region)[0])
    inputs = driver.read(run_dir / "hydro.inp")
    dt = step_of(inputs.scalar("hydro_time_step"))
    steps = (end - start) // dt
    times = start + dt * np.arange(1, steps + 1)
    clock["build"] = round(time.time() - t)

    ground = load_ground(a.region, pools_file, date.fromisoformat(START))  # the ground and its works as they stood when the run starts
    rivers = river_channels.load(a.region)
    out = {"run": [START, END], "step_s": dt, "seconds": clock, "runs": {}, "flooded_scheme": a.flooded_scheme,
           "tidal_pools": str(pools_file.name) if pools_file else None}
    daily = {}
    for label in a.runs:
        t = time.time()
        d = driver.drive(inputs, start, steps, s.tool)
        notes = []
        if "river" in label:
            for r in rivers:
                notes += tidal_network.add_river(d.net_op, d.run_op, r)
        if "ground" in label:
            for name, block in ground:
                notes += tidal_network.add_ground(d.net_op, d.run_op, block, name)
        if label == "forks":
            node_ids = list(d.net_op.node_ids)
            n446, n447 = node_ids.index(446), node_ids.index(447)
            moke = np.array(dict(d.run_op.inflow)[n447])
            fed = forks_inflow(times, moke)
            d.run_op.inflow = [(n, fed.tolist() if n == n446 else s_) for n, s_ in d.run_op.inflow]
            notes.append("node 446 fed the forks' measured flow less DWR's Mokelumne (forks_2024.json)")
        z, q, e = driver.run(d, flooded_scheme=a.flooded_scheme)
        clock[label] = round(time.time() - t)
        ids = list(d.net_op.node_ids)
        rec = {"notes": notes, "benson": against(STAGE, times, z[:, ids.index(WEIR_NODE)])}
        if "river" in label and STAGE_MCC.exists():
            for r in rivers:
                for g in r.get("gauges", []):
                    rec[f"{r['reach']}_{g}"] = against(STAGE_MCC, times, z[:, ids.index(("river", r["reach"], g))])
        if "river" in label:
            for r in rivers:
                mouth = q[:, [k for k, cid in enumerate(d.net_op.channel_ids) if cid == ("river", r["reach"], r["node"])][0], 1]
                rec[f"{r['reach']}_into_{r['node']}"] = {
                    "peak_m3s": round(float(mouth.max()), 1),
                    "peak_at": datetime.fromtimestamp(int(times[mouth.argmax()]), timezone.utc).isoformat()}
        if "ground" in label:
            rec["ground"] = ground_record(e, ground, start, dt, steps)
        daily[label] = (daily_net(q, start, dt), list(d.net_op.channel_ids))
        out["runs"][label] = rec
        print(f"{label}: {clock[label]} s; Benson's Ferry {rec['benson']}", flush=True)

    # Against DWR's network: the channels (DWR's own, which come first) whose daily flow changed most.
    if "dwr" in daily:
        base, ids = daily["dwr"]
        n = len(ids)
        for label, (d1, _) in daily.items():
            if label == "dwr":
                continue
            days = sorted(set(base) & set(d1))
            diff = np.array([d1[k][:n] - base[k] for k in days])
            worst = np.argsort(-np.abs(diff).max(axis=0))[:12]
            out["runs"][label]["channels_changed_most"] = [
                {"channel": ids[c] if not isinstance(ids[c], np.integer) else int(ids[c]),
                 "largest_daily_change_m3s": round(float(diff[np.abs(diff[:, c]).argmax(), c]), 2),
                 "on": days[int(np.abs(diff[:, c]).argmax())],
                 "mean_dwr_m3s": round(float(np.mean([base[k][c] for k in days])), 2)} for c in worst]
    a.json.write_text(json.dumps(out, indent=1, default=lambda v: v.item() if hasattr(v, "item") else str(v)) + "\n",
                      encoding="utf-8")
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ("ground", "notes", "channels_changed_most")}
                      for k, v in out["runs"].items()}, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
