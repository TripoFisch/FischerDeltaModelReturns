"""Starting the Delta network's salinity from the gauges (#192): the region's
side of `fdmr_plugins.transport.assimilate`, and its hindcast skill check.

    python -m fdmr_runner.assimilation skill REGION_DIR RUN_DIR STORE OUT.json [--fetch]
        [--every-days 3] [--spin-up-days 30] [--lead-days 14]
        [--ways once:10000:100,cycled:10000:100] [--cycle-days 3] [--cycle-hours 24]

The region's dsm2.toml `[assimilation]` says which gauges are given to the
analysis (`[[assimilation.stations]]`) and which are held out
(`[[assimilation.held_out]]`, and always every one of the cycle's
`[[ec_checks]]`, so the validation page keeps scoring against stations the
analysis never saw). A gauge is a store series (source, site, duration,
parameter) at a place on the region's DSM2 grid: `channel` and `distance` (its
units, ft, or "length"), or a QUAL `output` name. A gauge both given and held
out (the same series, or the same place) is refused. `use` says whether the
live forecast starts from the gauges; false, it starts from the model's own
state, as before (the default until the skill check shows it helps).

**The skill check** (`skill`) runs on a finished live run's folder (its
HYDRO tidefile and QUAL's own inputs, the run's first `days_back` days on
measured inputs). Our transport block runs the whole run once, free, from
QUAL's start. Then from every `--every-days` days after `--spin-up-days`,
up to the run's own time, a forecast of `--lead-days` days starts from the
gauges, each way asked (`--ways`, each mode:correlation length m:base; the
region's length and base, both modes, by default):

- `once`: one analysis at the forecast's start, as a live cycle would make it;
- `cycled`: an analysis every `--cycle-hours` over the `--cycle-days` before
  it, the last at the forecast's start, so the corrections have had time to
  spread into the water between the gauges.

Each against the free run over the same days, at every gauge: the daily
mean, lead day by lead day, against the measured daily mean (over the same
15-minute readings, a day with under half of them left out). Errors are
relative (|model - measured| / measured), so a fresh gauge counts as much as a
salty one. The held-out gauges are the test; the given ones show what the
analysis did. Skill is 1 - the assimilated forecast's mean relative error
over the free run's.

The flows are the run's own: HYDRO on measured inputs up to the run's time,
on the forecast's inputs after it. So a forecast starting more than
`--lead-days` before the run's time is scored on known flows: it tells how
long a corrected start lasts, not how the forecast's own inputs err.

`--fetch` first fetches every gauge's readings over the run into STORE (a
scratch store of the check's own: the live store is only read). OUT gets
the whole result as JSON, and a summary prints.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

DAY = 86_400
STEP = 900  # s: the gauges' readings and the samples compared, every 15 minutes
FT = 0.3048


def settings(cfg: dict) -> dict:
    """The region's `[assimilation]` with the block's defaults filled in."""
    from fdmr_plugins.transport import assimilate as oi

    a = dict(cfg.get("assimilation", {}))
    return {"use": bool(a.get("use", False)), "length_m": float(a.get("length_m", oi.LENGTH)),
            "error_ratio": float(a.get("error_ratio", oi.RATIO)), "window_h": float(a.get("window_h", oi.WINDOW_H)),
            "space": a.get("space", "log"), "base": float(a.get("base", 0.0)),
            "min_share": float(a.get("min_share", oi.MIN_SHARE)),
            "max_factor": float(a.get("max_factor", math.exp(oi.MAX_INNOVATION))),
            "stations": list(a.get("stations", [])), "held_out": list(a.get("held_out", [])) + list(cfg.get("ec_checks", []))}


def _key(e: dict) -> tuple:
    return (e.get("source"), str(e.get("site", "")).upper(), e.get("parameter"))


def points(entries: list[dict], g, qual_main: Path | None) -> tuple[list, list[dict], list[str]]:
    """Each gauge's place on the block's grid (`qual_driver.grid`): (name,
    channel index, distance m), the gauges placed, and why any was not."""
    from fdmr_plugins.dsm2 import qual_driver
    from fdmr_plugins.transport.observation import station

    out, kept, missed = [], [], []
    for e in entries:
        name = e.get("name") or e["site"]
        if "channel" in e:
            if e["channel"] not in g.channel_ids:
                missed.append(f"{name}: no channel {e['channel']}")
                continue
            c = g.channel_ids.index(e["channel"])
            d = g.lengths_ft[c] if str(e.get("distance", 0)).lower() == "length" else float(e.get("distance", 0))
            distance = float(d) if "operator" in e else min(float(d), float(g.lengths_ft[c]))
            out.append((name, c, distance * FT))
        elif "output" in e and qual_main is not None:
            found = [s for s in qual_driver.stations_from(qual_main, g, [e["output"]]) if s[1] != "pool"]
            if not found:
                missed.append(f"{name}: {e['output']} is not one of QUAL's output stations")
                continue
            out.append((name, found[0][1], found[0][2]))
        else:
            missed.append(f"{name}: no place (channel and distance, or output)")
            continue
        if "operator" in e:
            out[-1] = station((*out[-1], e["operator"]), g.net)
        kept.append(e)
    return out, kept, missed


def check_apart(given: list, given_entries: list[dict], held: list, held_entries: list[dict]) -> None:
    """Refuse a gauge both given to the analysis and held out: the same
    series, or the same place (within 1 m)."""
    keys = {_key(e) for e in given_entries}
    for e, p in zip(held_entries, held):
        if _key(e) in keys:
            raise ValueError(f"{e.get('name', e['site'])} is both given to the analysis and held out")
        for q in given:
            if q[1] == p[1] and abs(q[2] - p[2]) < 1.0:
                raise ValueError(f"{e.get('name', e['site'])} is held out at {q[0]}'s place, which the analysis is given")


def observed(store, entries: list[dict], g, last: int, through: int | None = None) -> np.ndarray:
    """Each gauge's readings by the grid's record, (last + 1, gauges), NaN
    where none: each reading at the record nearest its time, within half a
    record. For a forecast analysis, `through` excludes future observations
    before rounding to a record (including those just after the issue)."""
    out = np.full((last + 1, len(entries)), np.nan)
    t_end = g.t0 + last * g.dt
    if through is not None:
        t_end = min(t_end, through)
    for j, e in enumerate(entries):
        for v in store.values(e["source"], e["site"], e["parameter"], int(g.t0), int(t_end) + 1):
            r = (v.t - g.t0 + g.dt // 2) // g.dt
            if 0 <= r <= last and abs(v.t - (g.t0 + r * g.dt)) <= g.dt // 2:
                out[r, j] = v.value
    return out


def for_run(cfg: dict, store, g, qual_main: Path, now: int, last: int):
    """The analysis a live forecast starts from: once, after the record at
    `now` (UTC), on the gauges given, over the window before it. None when
    the region gives no gauges."""
    from fdmr_plugins.dsm2 import qual_driver
    from fdmr_plugins.transport.assimilate import Assimilation

    s = settings(cfg)
    if not s["stations"]:
        return None
    pts, kept, _ = points(s["stations"], g, qual_main)
    held, held_kept, _ = points(s["held_out"], g, qual_main)
    check_apart(pts, kept, held, held_kept)
    at = qual_driver.record_of(g, now)
    return Assimilation(g.net, pts, observed(store, kept, g, last, through=now), [at], int(s["window_h"] * 3600) // g.dt,
                        s["length_m"], s["error_ratio"], s["space"], s["min_share"], math.log(s["max_factor"]),
                        base=s["base"])


def daily_errors(t: np.ndarray, model: np.ndarray, free: np.ndarray, meas: np.ndarray, t_start: int,
                 days: int, min_share: float = 0.5) -> list[dict]:
    """Lead day by lead day from `t_start`: the measured daily mean and the
    two models' over the same readings (times `t`, 15-minute), a day with
    under `min_share` of its readings left out."""
    per_day = DAY // STEP
    out = []
    for d in range(days):
        sel = (t > t_start + d * DAY) & (t <= t_start + (d + 1) * DAY)
        ok = sel & np.isfinite(meas) & np.isfinite(model) & np.isfinite(free)
        if ok.sum() < min_share * per_day:
            continue
        out.append({"lead_day": d, "measured": float(meas[ok].mean()), "assimilated": float(model[ok].mean()),
                    "free": float(free[ok].mean())})
    return out


def summarise(rows: list[dict], lead_days: int) -> list[dict]:
    """Mean relative error by lead day, free and assimilated, and the skill."""
    out = []
    for d in range(lead_days):
        sel = [r for r in rows if r["lead_day"] == d and r["measured"] > 0]
        if not sel:
            continue
        ef = np.array([abs(r["free"] - r["measured"]) / r["measured"] for r in sel])
        ea = np.array([abs(r["assimilated"] - r["measured"]) / r["measured"] for r in sel])
        bf = np.array([(r["free"] - r["measured"]) / r["measured"] for r in sel])
        ba = np.array([(r["assimilated"] - r["measured"]) / r["measured"] for r in sel])
        out.append({"lead_day": d, "n": len(sel), "free_rel_error": round(float(ef.mean()), 4),
                    "assimilated_rel_error": round(float(ea.mean()), 4),
                    "free_rel_bias": round(float(bf.mean()), 4), "assimilated_rel_bias": round(float(ba.mean()), 4),
                    "skill": round(1.0 - float(ea.mean()) / float(ef.mean()), 4) if ef.mean() > 0 else None,
                    "better_share": round(float((ea < ef).mean()), 3)})
    return out


def skill(region: Path, run_dir: Path, store_path: Path, fetch: bool = False, every_days: float = 3.0,
          spin_up_days: float = 30.0, lead_days: int = 14, ways: tuple[tuple[str, float, float], ...] = (),
          cycle_days: float = 3.0, cycle_hours: float = 24.0,
          cell_length: float | None = None, keep_rows: bool = False, progress=print) -> dict:
    """The hindcast skill check (the module's docstring)."""
    import h5py

    from fdmr_plugins.dsm2 import output, qual_driver
    from fdmr_plugins.transport import CELL_LENGTH
    from fdmr_store import Store

    from . import delta

    t_all = time.time()
    cfg = delta.load(region) or {}
    s = settings(cfg)
    if not s["stations"]:
        raise ValueError("the region gives the analysis no gauges ([[assimilation.stations]] in dsm2.toml)")
    for w in ways:
        if w[0] not in ("once", "cycled") or w[1] <= 0:
            raise ValueError(f"no way {w[0]!r} at {w[1]} m: once or cycled, at a length above 0")
    tool = str(delta.DSM2_ROOT / "bin" / "dsstool")
    tf, main = output.tidefile(run_dir), run_dir / "qual_ec.inp"
    g = qual_driver.grid(tf, cell_length or CELL_LENGTH)
    with h5py.File(tf, "r") as f:
        last = f["hydro/data/channel flow"].shape[0] - 1
    now = int(datetime.strptime(run_dir.name[:14], "%Y%m%dT%H%MZ").replace(tzinfo=timezone.utc).timestamp())
    given, given_e, missed = points(s["stations"], g, main)
    held, held_e, missed_h = points(s["held_out"], g, main)
    check_apart(given, given_e, held, held_e)
    store = Store(store_path)
    if fetch:
        from fdmr_adapters.cdec import SOURCE as CDEC
        from fdmr_adapters.cdec import CdecAdapter

        by_duration: dict = {}
        for e in given_e + held_e:
            if e["source"] == CDEC:
                by_duration.setdefault(e.get("duration", "E"), set()).add(e["site"])
        for dur, sites in by_duration.items():
            sites_l, got = sorted(sites), {}
            for k in range(0, len(sites_l), 5):  # a few stations a request: 90 days of 15-minute readings each
                got.update(CdecAdapter(store).fetch_many(sites_l[k:k + 5], ["specific_conductance"], int(g.t0),
                                                         int(g.t0 + last * g.dt), dur))
            progress(f"fetched {sum(got.values())} readings at {len(got)} of {len(sites)} gauges ({dur})")
    obs_all = observed(store, given_e + held_e, g, last)
    store.close()
    times = g.t0 + g.dt * np.arange(last + 1, dtype=np.int64)
    src = qual_driver.sources(main, g, times, tool)
    t_q, c0 = qual_driver.qual_start(main)
    result = hindcast(tf, src, g, qual_driver.record_of(g, t_q), last, now, c0, s, given, held, obs_all, every_days,
                      spin_up_days, lead_days, ways, cycle_days, cycle_hours, keep_rows, progress)
    result.update({"run": run_dir.name, "not_placed": missed + missed_h})
    result["seconds"]["total"] = round(time.time() - t_all)
    return result


def hindcast(water, src, g, first: int, last: int, now: int, c0: float, s: dict, given: list, held: list,
             obs_all: np.ndarray, every_days: float = 3.0, spin_up_days: float = 30.0, lead_days: int = 14,
             ways: tuple = (), cycle_days: float = 3.0, cycle_hours: float = 24.0, keep_rows: bool = False,
             progress=print) -> dict:
    """The skill check's forecasts and scores on any water the block runs on
    (`qual_driver.run`'s): `s`, the region's `settings`; `given` and `held`,
    the gauges' places; `obs_all`, their readings by record (`observed`),
    the given first; `now`, the end of the measured inputs (UTC)."""
    from fdmr_plugins.dsm2 import qual_driver
    from fdmr_plugins.transport.assimilate import Assimilation, Gain, snapshot

    ways = ways or tuple((m, s["length_m"], s["base"]) for m in ("once", "cycled"))
    for m, length, _ in ways:
        if m not in ("once", "cycled") or length <= 0:
            raise ValueError(f"no way {m!r} at {length} m: once or cycled, at a length above 0")
    modes = sorted({w[0] for w in ways})
    n_given = len(given)
    every = STEP // g.dt
    per_day = DAY // g.dt
    window = int(s["window_h"] * 3600) // g.dt
    lead = int(lead_days * per_day)

    def aligned(r: int) -> int:  # on the free run's 15-minute samples
        return first + ((r - first) // every) * every

    starts = []
    r = aligned(first + int(spin_up_days * per_day))
    end_r = min(qual_driver.record_of(g, now), last - per_day)
    while r <= end_r:
        starts.append(r)
        r = aligned(r + int(every_days * per_day))
    if not starts:
        raise ValueError("the run is too short for a forecast after the spin-up")
    cyc_step, cyc_back = int(cycle_hours * 3600) // g.dt, int(cycle_days * per_day)

    def analyses(t0: int, mode: str) -> list[int]:
        if mode == "once":
            return [t0]
        k = max(1, cyc_back // cyc_step)
        return [t0 - (k - j) * cyc_step for j in range(1, k + 1)]

    def branch_start(t0: int, mode: str) -> int:
        return aligned(analyses(t0, mode)[0] - window - every)

    need = {branch_start(t0, m) for t0 in starts for m in modes}
    snaps: dict = {}

    def keep(r: int, tr, *_):
        if r in need:
            snaps[r] = snapshot(tr)

    all_pts = given + held
    t = time.time()
    progress(f"free run: {len(all_pts)} gauges ({n_given} given, {len(held)} held out), records {first} to {last}")
    rec_f, out_f, _, check_f = qual_driver.run(water, src, g, first, last, all_pts, c0, every=every, tally=keep)
    free_s = round(time.time() - t)
    t_free = g.t0 + rec_f * g.dt
    obs_at = obs_all[rec_f]

    result: dict = {
        "now": delta_utc(now), "settings": {k: v for k, v in s.items() if k not in ("stations", "held_out")},
        "cell_length_m": float(g.net.cell_length), "given": [p[0] for p in given], "held_out": [p[0] for p in held],
        "forecasts": [delta_utc(int(g.t0 + x * g.dt)) for x in starts],
        "measured_inputs_to": delta_utc(now), "lead_days": lead_days,
        "free_mass_check": {k: (round(v, 3) if isinstance(v, float) else v) for k, v in check_f.items()},
        "seconds": {"free": free_s}, "ways": [],
    }
    # How far each held-out gauge is from the nearest gauge given, along the channels.
    gain0 = Gain(g.net, all_pts, s["length_m"], s["error_ratio"])
    d = gain0.distance["points"]
    result["held_out_nearest_given_km"] = {held[j][0]: round(float(d[n_given + j, :n_given].min()) / 1000, 2)
                                           for j in range(len(held))}
    gains: dict = {}
    for mode, length, base in ways:
        if length not in gains:
            gains[length] = Gain(g.net, given, length, s["error_ratio"])
        gain = gains[length]
        t = time.time()
        rows: dict = {"held_out": [], "given": []}
        logs = []
        for t0 in starts:
            b0 = branch_start(t0, mode)
            at = analyses(t0, mode)
            a = Assimilation(g.net, given, obs_all[:, :n_given], at, window, length, s["error_ratio"], s["space"],
                             s["min_share"], math.log(s["max_factor"]), gain=gain, base=base)
            stop = min(t0 + lead, last)
            rec_b, out_b, _, chk = qual_driver.run(water, src, g, b0, stop, all_pts, c0, every=every,
                                                   start=snapshot(snaps[b0]), assimilate=a)
            logs.append({"start": delta_utc(int(g.t0 + t0 * g.dt)), "analyses": len(a.log),
                         "used": [e["used"] for e in a.log], "salt_added": sum(e["salt_added"] for e in a.log),
                         "unaccounted": chk["unaccounted"],
                         "innovations": {x["name"]: x.get("innovation") for x in a.log[-1]["gauges"]} if a.log else {}})
            t_b = g.t0 + rec_b * g.dt
            idx = np.searchsorted(t_free, t_b)
            ok = (idx < len(t_free)) & (t_free[np.minimum(idx, len(t_free) - 1)] == t_b)
            for j, p in enumerate(all_pts):
                model = np.where(ok, out_b[:, j], np.nan)
                free = np.where(ok, out_f[np.minimum(idx, len(t_free) - 1), j], np.nan)
                meas = np.where(ok, obs_at[np.minimum(idx, len(t_free) - 1), j], np.nan)
                group = "given" if j < n_given else "held_out"
                for e in daily_errors(t_b, model, free, meas, int(g.t0 + t0 * g.dt), lead_days, s["min_share"]):
                    rows[group].append({"gauge": p[0], "start": delta_utc(int(g.t0 + t0 * g.dt)),
                                        "measured_inputs": bool(g.t0 + t0 * g.dt + (e["lead_day"] + 1) * DAY <= now), **e})
        way = {"length_m": length, "mode": mode, "base": base, "seconds": round(time.time() - t),
               "held_out": summarise(rows["held_out"], lead_days), "given": summarise(rows["given"], lead_days),
               "held_out_known_flows": summarise([r for r in rows["held_out"] if r["measured_inputs"]], lead_days),
               "per_gauge": per_gauge(rows, held, n_given), "forecasts": logs}
        if keep_rows:
            way["rows"] = rows
        result["ways"].append(way)
        progress(f"{mode} at {length / 1000:g} km, base {base:g}: {way['seconds']} s; " + report_line(way))
    return result


def per_gauge(rows: dict, held: list, n_given: int) -> dict:
    """Each held-out gauge's mean relative error over the first three lead days, free and assimilated."""
    out = {}
    for name in [p[0] for p in held]:
        sel = [r for r in rows["held_out"] if r["gauge"] == name and r["lead_day"] < 3 and r["measured"] > 0]
        if sel:
            ef = float(np.mean([abs(r["free"] - r["measured"]) / r["measured"] for r in sel]))
            ea = float(np.mean([abs(r["assimilated"] - r["measured"]) / r["measured"] for r in sel]))
            out[name] = {"days": len(sel), "free_rel_error": round(ef, 4), "assimilated_rel_error": round(ea, 4)}
    return out


def report_line(way: dict) -> str:
    h = {r["lead_day"]: r for r in way["held_out"]}
    parts = [f"day {d}: {h[d]['free_rel_error']:.3f} -> {h[d]['assimilated_rel_error']:.3f}"
             for d in (0, 1, 3, 7, 13) if d in h]
    return "held out, mean relative error free -> assimilated: " + ", ".join(parts)


def delta_utc(t: int) -> str:
    return datetime.fromtimestamp(int(t), timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def markdown(result: dict) -> str:
    """The result's tables, for tools/validation/assimilation/README.md."""
    lines = [f"Run {result['run']} (measured inputs to {result['measured_inputs_to']}), "
             f"{len(result['forecasts'])} forecasts of {result['lead_days']} days, "
             f"{len(result['given'])} gauges given, {len(result['held_out'])} held out.", ""]
    for way in result["ways"]:
        lines += [f"**{way['mode']}, L = {way['length_m'] / 1000:g} km, base {way['base']:g}** "
                  "(held-out gauges; mean relative error of the daily mean)", "",
                  "| lead day | n | free | assimilated | skill | assimilated better |", "|---|---|---|---|---|---|"]
        for r in way["held_out"]:
            sk = "" if r["skill"] is None else f"{r['skill']:+.3f}"
            lines.append(f"| {r['lead_day']} | {r['n']} | {r['free_rel_error']:.3f} | {r['assimilated_rel_error']:.3f} | "
                         f"{sk} | {r['better_share']:.0%} |")
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sk = sub.add_parser("skill", help="the hindcast skill check on a finished live run")
    sk.add_argument("region", type=Path)
    sk.add_argument("run", type=Path, help="a live run's folder (fdmr_runner.delta's WORK_DIR/<stamp>)")
    sk.add_argument("store", type=Path, help="the store to read the gauges from (with --fetch, a scratch store)")
    sk.add_argument("out", type=Path)
    sk.add_argument("--fetch", action="store_true", help="fetch every gauge's readings over the run into STORE first")
    sk.add_argument("--every-days", type=float, default=3.0)
    sk.add_argument("--spin-up-days", type=float, default=30.0)
    sk.add_argument("--lead-days", type=int, default=14)
    sk.add_argument("--ways", default="", help="mode:length m:base, comma-separated (once:10000:100); "
                    "the region's length and base, once and cycled, by default")
    sk.add_argument("--cycle-days", type=float, default=3.0)
    sk.add_argument("--cycle-hours", type=float, default=24.0)
    sk.add_argument("--cell-length", type=float)
    sk.add_argument("--rows", action="store_true", help="keep every gauge's every lead day in OUT")
    a = ap.parse_args(argv)
    ways = tuple(parse_way(w) for w in a.ways.split(",") if w.strip())
    res = skill(a.region, a.run, a.store, a.fetch, a.every_days, a.spin_up_days, a.lead_days, ways,
                a.cycle_days, a.cycle_hours, a.cell_length,
                a.rows, progress=lambda m: print(m, flush=True))
    a.out.parent.mkdir(parents=True, exist_ok=True)
    a.out.write_text(json.dumps(plain(res), separators=(",", ":"), allow_nan=False), encoding="utf-8")
    print(markdown(res))
    print(f"done in {res['seconds']['total']} s: {a.out}")
    return 0


def parse_way(text: str) -> tuple[str, float, float]:
    """One way of the skill check, "mode:length m:base"."""
    parts = text.strip().split(":")
    if len(parts) != 3:
        raise ValueError(f"a way is mode:length m:base, not {text!r}")
    return parts[0], float(parts[1]), float(parts[2])


def plain(x):
    """The result as JSON takes it: numpy's numbers as Python's, NaN as null."""
    if isinstance(x, dict):
        return {str(k): plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (int, np.integer)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return float(x) if math.isfinite(float(x)) else None
    return x


if __name__ == "__main__":
    sys.exit(main())
