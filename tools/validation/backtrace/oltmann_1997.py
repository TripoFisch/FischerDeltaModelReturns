"""The USGS's 1997 Mossdale dye release traced back from the stations that saw it (#196).

    python oltmann_1997.py REGION WORK [--json OUT] [--reach GEOMETRY DAYS] [--no-lock]

1. HYDRO on DWR's historical inputs for spring 1997 (the DSM2 2023.01
   historical update, ref:dwr2023dsm2input, as the #169 experiments run it),
   from 10 April to 9 May 1997, into WORK/run.
2. The run published as the viewer reads a network reach: its geometry and
   its day files from 20 April to 9 May (WORK/published), as the live cycle
   writes them (fdmr_runner.delta.publish_run, without the quality).
3. The release (oltmann_1997.toml, from ref:oltmann1998dye) carried forward
   on those flows, and traced back from each station at the times it was
   measured there (fdmr_runner.backtrace), and scored: README.md.

`--reach GEOMETRY DAYS` skips 1 and 2 and scores on a reach already
published (the run's own, again; or, to try the scoring, any reach whose
days cover the release, with `--at` moving the case's times).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import tomllib
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "python"))

from fdmr_runner import backtrace as bt  # noqa: E402

DAY = 86_400
HOUR = 3600
PST = 8 * HOUR
RUN_FROM, RUN_TO = "1997-04-10", "1997-05-09"  # HYDRO: three weeks of spin-up before the release
DAYS_FROM = "1997-04-20"  # the day files published (UTC days), to RUN_TO
STEP = 900  # s, every quarter hour
PARCELS = 4000
SHARE = 0.2  # the bar: within a fifth of the travel time, and of the distance (README.md)


def utc(local: str, clock: str = "PST") -> int:
    """A local clock time as UTC seconds."""
    off = {"PST": PST, "PDT": 7 * HOUR}[clock]
    return int(datetime.fromisoformat(local).replace(tzinfo=timezone.utc).timestamp()) + off


def stamp(t: float | None) -> str | None:
    return None if t is None else (datetime.fromtimestamp(t, timezone.utc) - timedelta(seconds=PST)).strftime("%Y-%m-%d %H:%M PST")


def older_set(region: Path) -> dict[str, str]:
    """DWR's 2023.01 historical set, as the region's dsm2.toml names it (older_inputs): 1997 is before the 2026 set."""
    from fdmr_runner.delta import load as load_dsm2

    return load_dsm2(region)["older_inputs"]


def hydro(region: Path, work: Path, lock: str | None) -> Path:
    """HYDRO for the run's window on DWR's historical inputs; returns the run folder."""
    from fdmr_plugins import flooded
    from fdmr_plugins.dsm2 import study

    from fdmr_runner import experiment
    from fdmr_runner.delta import load as load_dsm2

    cfg = load_dsm2(region)
    if cfg.get("reservoir_surveys"):
        cfg = {**cfg, "reservoir_tables": flooded.load_surveys(region / cfg["reservoir_surveys"])}
    # DWR's 2023.01 set, as dsm2.toml names it (older_inputs); settings_for finds its study below the set's top folder.
    exp = dict(older_set(region))
    s = experiment.settings_for(cfg, exp)
    run_dir = work / "run"
    start, end = experiment.midnight(RUN_FROM), experiment.midnight(RUN_TO) + DAY
    summary = study.build(s, run_dir, start, end, [])
    print(f"built {run_dir}: {len(summary.get('filled', []))} series from DWR's own", flush=True)
    tmp = experiment.DSM2_ROOT.parent / "qt"
    tmp.mkdir(exist_ok=True)
    from fdmr_plugins.dsm2 import inp

    config = run_dir / "config.inp"
    config.write_text(inp.set_envvars(config.read_text(encoding="utf-8"), {"TEMPDIR": str(tmp)}), encoding="utf-8")
    with experiment.held(lock):
        secs = study.run_hydro(s, run_dir)
    print(f"hydro {secs:.0f} s", flush=True)
    return run_dir


def publish(region: Path, run_dir: Path, out: Path) -> tuple[Path, Path]:
    """The run as a network reach: (geometry file, folder of day files)."""
    from fdmr_plugins.dsm2 import fields, grid, output

    from fdmr_runner.delta import DSM2_ROOT, with_banks
    from fdmr_runner.delta import load as load_dsm2

    cfg = load_dsm2(region)
    tidefile = output.tidefile(run_dir)
    channels, nodes = grid.load(str(DSM2_ROOT / "inputs" / cfg["grid"]), grid.read_channels(tidefile))
    reach = cfg["reach"]
    extras = grid.read_extras(tidefile)
    exports = cfg.get("exports", {})
    params = with_banks(grid.read_params(tidefile), channels, region)
    geo = grid.add_extras(grid.geometry(reach, channels, nodes, widths=grid.read_widths(tidefile), params=params),
                          extras, nodes, exports, centres=cfg.get("pool_centres"))
    out.mkdir(parents=True, exist_ok=True)
    gpath = out / f"{reach}.json"
    gpath.write_text(json.dumps(geo, separators=(",", ":")), encoding="utf-8")
    start = int(datetime.fromisoformat(DAYS_FROM).replace(tzinfo=timezone.utc).timestamp())
    end = int(datetime.fromisoformat(RUN_TO).replace(tzinfo=timezone.utc).timestamp())
    days = fields.write_days(tidefile, reach, out / reach, start, end,
                             node_ids=[n["id"] for n in geo["nodes"]], extras=extras, exports=set(exports))
    print(f"published {len(days)} days, {days[0]} to {days[-1]}", flush=True)
    return gpath, out / reach


def score(case: dict, reach: bt.Reach, shift: int = 0, parcels: int = PARCELS) -> dict:
    """The case on a reach: forward, back, and the scores. `shift` (s) moves
    every time of the case, to try the scoring on other days' flows."""
    clock = case.get("clock", "PST")
    rel = case["release"]
    t_rel = utc(rel["time"], clock) + shift
    c, f, off = bt.locate(reach, rel["lon"], rel["lat"])
    ids = [e["id"] for e in reach.geometry["elements"]]
    names = {i: n.get("name") or f"junction {n['id']}" for i, n in enumerate(reach.geometry["nodes"])}
    names |= {reach.nodes + i: f"pool {p['id']}" for i, p in enumerate(reach.geometry.get("pools") or [])}
    from_rel = bt.Along(reach, c, f)
    out: dict = {"release": {**rel, "utc": t_rel, "channel": ids[c], "fraction": round(f, 3), "off_m": round(off, 1)},
                 "parcels": parcels, "window_m": bt.WINDOW_M, "dispersion_m2_s": bt.DISPERSION, "bar_share": SHARE,
                 "stations": {}}
    stations = {}
    for s in case["station"]:
        sc, sf, soff = bt.locate(reach, s["lon"], s["lat"])
        stations[s["name"]] = (sc, sf)
        out["stations"][s["name"]] = {"place": s["place"], "channel": ids[sc], "fraction": round(sf, 3),
                                      "off_m": round(soff, 1), "path_m": round(float(from_rel.of([sc], [sf])[0]), 0)}
    last = max(utc(s["peak"], clock) for s in case["station"]) + shift
    clock0 = time.time()
    fw = bt.forward(reach, (c, f), t_rel, last + 2 * DAY, STEP, stations, parcels)
    out["forward_seconds"] = round(time.time() - clock0, 1)

    def trace(at: tuple[int, float], samples: list[tuple[float, float]]) -> dict:
        """Back from `at` at each (time, weight), weighted: the passage at the
        release place, the footprint at the release time, the sources."""
        each = max(500, parcels // max(1, len(samples)) * 4) if len(samples) > 4 else parcels
        parts = []
        for k, (t_seen, wgt) in enumerate(samples):
            b = bt.back(reach, at, t_seen, t_rel - 2 * DAY, STEP, from_rel, each, seed=2031 + k, keep=t_rel)
            b["footprint"] = bt.footprint(b["distances_at_keep"], each)
            parts.append((wgt, b))
        w = bt.weighted(parts)
        w["passage"] = bt.passage(w["t"], w["share"])
        w["parcels_each"] = each
        return w

    for s in case["station"]:
        name = s["name"]
        r = out["stations"][name]
        p = bt.passage(fw["t"], fw["share"][name])
        peak = utc(s["peak"], clock) + shift
        r["forward"] = {"peak": stamp(p["peak"]), "centre": stamp(p["centre"]), "first": stamp(p["first"]),
                        "peak_share": round(p["peak_share"], 4),
                        "peak_error_h": None if p["peak"] is None else round((p["peak"] - peak) / HOUR, 2),
                        "measured_peak": s["peak"], "measured_first": s.get("first")}
        samples = [(utc(t, clock) + shift, float(v)) for t, v in s["samples"]]
        if s.get("curve"):
            samples = bt.hourly(samples)
        clock0 = time.time()
        w = trace(stations[name], samples)
        p = w["passage"]
        travel = peak - t_rel
        bar_h = SHARE * travel / HOUR
        err = None if p["centre"] is None else (p["centre"] - t_rel) / HOUR
        median = w["footprint"].get("median_m")
        bar_m = SHARE * r["path_m"]
        r["back"] = {
            "traces": len(samples), "parcels_each": w["parcels_each"], "seconds": round(time.time() - clock0, 1),
            "at_release_place": {"peak": stamp(p["peak"]), "centre": stamp(p["centre"]), "peak_share": round(p["peak_share"], 4),
                                 "centre_error_h": None if err is None else round(err, 2),
                                 "peak_error_h": None if p["peak"] is None else round((p["peak"] - t_rel) / HOUR, 2),
                                 "bar_h": round(bar_h, 1), "within_bar": err is not None and abs(err) <= bar_h},
            "at_release_time": {**{k: (round(v, 4) if isinstance(v, float) else v) for k, v in w["footprint"].items()},
                                "bar_m": round(bar_m, 0), "within_bar": median is not None and median <= bar_m},
            "sources": {(names.get(k, str(k)) if k >= 0 else "sea"): round(v, 4)
                        for k, v in sorted(w["sources"].items(), key=lambda kv: -kv[1])},
        }
        # The round trip on the same flows: back from the forward run's own
        # passage there, weighted by it. What it misses is the engine's; what
        # the measured trace misses beyond it is the flows'.
        own = bt.from_curve(fw["t"], fw["share"][name])
        if own:
            w = trace(stations[name], own)
            p = w["passage"]
            fp = w["footprint"]
            r["round_trip"] = {"traces": len(own), "centre": stamp(p["centre"]),
                               "centre_error_h": None if p["centre"] is None else round((p["centre"] - t_rel) / HOUR, 2),
                               "median_m": None if fp.get("median_m") is None else round(fp["median_m"], 0),
                               "within_2000_m": round(fp["within_2000_m"], 4)}
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("region")
    ap.add_argument("work")
    ap.add_argument("--json", default=None, help="write the results here (default WORK/oltmann_1997.json)")
    ap.add_argument("--reach", nargs=2, metavar=("GEOMETRY", "DAYS"), help="score on a reach already published")
    ap.add_argument("--at", default=None, help="with --reach: move the release to this time (ISO, UTC), to try the scoring")
    ap.add_argument("--parcels", type=int, default=PARCELS)
    ap.add_argument("--no-lock", action="store_true", help="run HYDRO without the experiments' lock")
    args = ap.parse_args(argv)
    region, work = Path(args.region), Path(args.work)
    work.mkdir(parents=True, exist_ok=True)
    case = tomllib.loads((HERE / "oltmann_1997.toml").read_text(encoding="utf-8"))
    shift = 0
    if args.reach:
        gpath, days = Path(args.reach[0]), Path(args.reach[1])
        if args.at:
            at = int(datetime.fromisoformat(args.at).replace(tzinfo=timezone.utc).timestamp())
            shift = at - utc(case["release"]["time"], case.get("clock", "PST"))
    else:
        lock = None
        if not args.no_lock:
            from fdmr_runner import lock as runner_lock

            lock = str(runner_lock.EXPERIMENT_LOCK)
            os.nice(runner_lock.EXPERIMENT_NICE)
        run_dir = hydro(region, work, lock)
        gpath, days = publish(region, run_dir, work / "published")
    reach = bt.load_reach(gpath, days)
    result = score(case, reach, shift, args.parcels)
    result["flows"] = "given" if args.reach else f"HYDRO on DWR's {older_set(region)['inputs']}, {RUN_FROM} to {RUN_TO}"
    if shift:
        result["shifted_s"] = shift
    path = Path(args.json) if args.json else work / "oltmann_1997.json"
    path.write_text(json.dumps(result, indent=1), encoding="utf-8")
    for name, r in result["stations"].items():
        b = r["back"]
        print(f"{name}: forward peak {r['forward']['peak']} (measured {r['forward']['measured_peak']}, "
              f"{r['forward']['peak_error_h']} h); back at the release place {b['at_release_place']['centre']} "
              f"({b['at_release_place']['centre_error_h']} h, bar {b['at_release_place']['bar_h']} h); "
              f"median {b['at_release_time']['median_m']} m from it at the release time (bar {b['at_release_time']['bar_m']} m)",
              flush=True)
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
