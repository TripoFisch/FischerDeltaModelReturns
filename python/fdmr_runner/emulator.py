"""A fast emulator of our own Delta model, for screening what-ifs (#193):
trained only on the model's own runs, it answers "roughly what happens to
the salinity and X2 if ..." in seconds, with the full run one click away.
It is never the published forecast.

    python -m fdmr_runner.emulator build    REGION OUT [RUN_DIR...] [--group NAME=GLOB] [--drop NAME]
    python -m fdmr_runner.emulator train    REGION OUT
    python -m fdmr_runner.emulator evaluate REGION OUT [--publish DIR]
    python -m fdmr_runner.emulator predict  REGION OUT SPEC [--run RUN_DIR | --runs RUNS_DIR] [--store FILE]

REGION holds `emulator.toml`; OUT is the emulator's own folder (training.json,
model.json, skill.json, the baselines it has read).

**The training set** (`build`) is read from finished DSM2 run folders, each
the model as it ran: its tidefile (HYDRO's or our solver's) and QUAL's EC.
Per day (Pacific Standard Time, DSM2's clock; a day counts with `min_hours`
of records):

- the net flow into the network from every boundary and every withdrawal,
  the island diversions and returns included: the sum of the tidefile's
  external flows (`qext flow`), so it is the run's own water balance, not
  a separate estimate of the Delta's outflow;
- each named group of external flows (emulator.toml [[flows]]: the rivers,
  the exports);
- the sea's water: QUAL's EC in the channel at the seaward boundary
  ([sea]); each river's water: QUAL's EC in the channel where it comes in
  ([[river]]);
- the tide's daily range and mean level in the boundary channel ([tide]);
- the target: QUAL's daily mean EC in each station's channel ([[station]]).

Each run belongs to a group (by default the year of its middle day), and
the hold-out check leaves out one group at a time. The first `spinup_days`
of a run are not targets: QUAL and the antecedent flow are still settling.

**The model** is fitted per station, six numbers each, so that its form,
not the data, carries the physics a what-if leans on:

- the antecedent outflow G (Denton 1993, ref:denton1993, in the form
  Hutton et al. 2016 give, ref:hutton2016, their eq. 2):
  dG/dt = (Q - G) G / beta, solved exactly for each day's Q. Q is the net
  flow less `pull` times the withdrawals (emulator.toml `pull`, the export
  group): the station's own share of the exports' draw, 0 to 2;
- the salt: EC = EC_river + (EC_sea - EC_river) exp(-a (G / 1000)^p (R / R0)^-q),
  R the tide's daily range and R0 its training mean, and EC_river a mixture
  w EC_first + (1 - w) EC_second of the two river waters, 0 <= w <= 1.
  That is Denton's salinity law (Hutton et al.'s eq. 1) with DWR's shape
  exponent p (Ateljevich 2001, ref:ateljevich2001) and the tide's range
  and the river waters added.

So every emulated value lies between the river water and the sea's, as a
mixture of waters must (salt is neither made nor lost), and more outflow
never makes a station saltier: the conservation is in the form, not a
penalty in the fit (Bertels and Willems 2023, ref:bertels2023, built mass
conservation into a network's architecture for salt in Belgium's
waterways, and found it more accurate under new conditions than the
reference networks without it). A free network as DWR's group trains on
DSM2 (Qi et al. 2022, ref:qi2022: 30 years, 28 stations, a 118-day
memory) needs far more runs than this archive holds. The
fit is least squares on log EC (scipy's trust-region reflective), from
three starts.

**A what-if** (`predict`, and the what-ifs' endpoint `POST /whatif/quick`)
is answered on the newest run: its forcing with the what-if's flow changes
made (a release's change reaches the Delta `travel_days` later, unchanged in
size: emulator.toml [[release]]), the emulator run on both, and its change
added to the full model's own EC at each station (so the answer is the
model's baseline moved by the emulator's difference, not the emulator's
own level). X2 is placed from the stations' daily EC as DWR's CX2 is
(fdmr_runner.isohaline.crossing between the [x2] sites). Every changed day
is checked against the training envelope (each input's range in the
training set): outside it the answer says so and defers to the full model.
A breach, a gate or a barrier is not an emulator input: those what-ifs go
to the full model. A station whose hold-out skill (below) is under
`min_nse` on typical days, or that has not been scored, gets no answer:
the what-if lists it as low skill and leaves it to the full run, because a
station the form cannot follow also does not move when the what-if changes
the flows, and "no change" would read as an answer.

**The skill** (`evaluate`) is the hold-out check against the full model:
each group left out in turn, fitted on the rest, and scored on the left-out
runs with the standard measures (fdmr_plugins.measures), per station and
for X2, the days inside the training's 5-95% range of outflow, exports and
the sea's EC apart from the extremes beyond it.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import math
import sys
import time
import tomllib
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from fdmr_adapters.units import CFS
from fdmr_plugins import measures
from fdmr_plugins.dsm2 import output
from fdmr_plugins.dsm2.dss import PST
from fdmr_plugins.dsm2.fields import interval_s, tidefile_start

from . import isohaline

DAY = 86_400
G_SCALE = 1000.0  # m3/s: G is used as G / G_SCALE, so `a` is of order one
G_MIN = 1.0  # m3/s: the antecedent outflow never falls below this (it would never recover from 0)
BLOCK = 2880  # tidefile records read at a time (10 days of 5-minute records)
# The six numbers per station, their bounds and the starts tried (FDMR's choice).
PARAMS = ("a", "p", "w", "q", "pull", "beta")
LOWER = np.array([1e-3, 0.1, 0.0, -1.0, 0.0, 50.0])
UPPER = np.array([1e3, 3.0, 1.0, 3.0, 2.0, 1e5])
STARTS = ([1.0, 1.0, 0.5, 0.5, 0.3, 2000.0], [3.0, 0.5, 0.8, 1.0, 0.1, 500.0], [0.3, 1.5, 0.2, 0.0, 0.8, 10_000.0])
ENVELOPE_PCT = (5, 95)  # the typical range; beyond it a day is an extreme
TRAILING = 30  # days: the envelope also checks the outflow's trailing mean
MIN_NSE = 0.5  # a station's what-if is answered only with at least this hold-out NSE on typical days (FDMR's choice; emulator.toml min_nse)


# --------------------------------------------------------------------------- config


def load(region_dir: Path) -> dict | None:
    p = Path(region_dir) / "emulator.toml"
    return tomllib.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def feature_names(cfg: dict) -> list[str]:
    return (["q_net"] + [f"q_{g['id']}" for g in cfg.get("flows", [])] + ["ec_sea"]
            + [f"ec_{r['id']}" for r in cfg["river"]] + ["tide_range", "tide_mean"])


def stations(cfg: dict) -> list[str]:
    return [s["site"] for s in cfg["station"]]


# --------------------------------------------------------------------------- reading a run


def day_of(t: int | np.ndarray) -> int | np.ndarray:
    """The day number (days since 1970) of a UTC time, on DSM2's Pacific Standard Time clock."""
    return (t - PST) // DAY


def iso(day: int) -> str:
    return datetime.fromtimestamp(day * DAY, timezone.utc).strftime("%Y-%m-%d")


def _daily(t0: int, step: int, values: np.ndarray, min_hours: float) -> dict[int, float]:
    """Each day's mean of a regular series, where the day has `min_hours` of finite records."""
    v = np.asarray(values, dtype=float)
    d = day_of(t0 + step * np.arange(len(v)))
    ok = np.isfinite(v)
    out = {}
    if not ok.any():
        return out
    days, inv = np.unique(d[ok], return_inverse=True)
    s, n = np.bincount(inv, v[ok]), np.bincount(inv)
    need = min_hours * 3600 / step
    for k, day in enumerate(days):
        if n[k] >= need:
            out[int(day)] = float(s[k] / n[k])
    return out


def _daily_range(t0: int, step: int, values: np.ndarray, min_hours: float) -> dict[int, float]:
    v = np.asarray(values, dtype=float)
    d = day_of(t0 + step * np.arange(len(v)))
    out = {}
    need = min_hours * 3600 / step
    for day in np.unique(d):
        x = v[(d == day) & np.isfinite(v)]
        if len(x) >= need:
            out[int(day)] = float(x.max() - x.min())
    return out


def qext_daily(tidefile: Path, groups: dict[str, list[str]], min_hours: float) -> dict[str, dict[int, float]]:
    """Each day's mean net external flow (m3/s, into the network positive: the
    sum of every external flow) and each group's, read a block at a time."""
    import h5py

    with h5py.File(tidefile, "r") as f:
        names = [x["name"].decode().strip().lower() for x in f["hydro/geometry/qext"][:]]
        ds = f["hydro/data/qext flow"]
        t0, step = tidefile_start(ds.attrs["start_time"][0]), interval_s(ds.attrs["interval"][0])
        cols = {g: [names.index(n.lower()) for n in members if n.lower() in names] for g, members in groups.items()}
        missing = {g: [n for n in members if n.lower() not in names] for g, members in groups.items()}
        if any(missing.values()):
            print(f"  {tidefile.name}: external flows not in the run: {json.dumps({g: m for g, m in missing.items() if m})}", file=sys.stderr)
        rows = ds.shape[0]
        total = np.empty(rows)
        each = {g: np.empty(rows) for g in groups}
        for a in range(0, rows, BLOCK):
            x = ds[a:a + BLOCK, :]  # as stored (float32): the what-ifs' endpoint reads this within 256 MB
            total[a:a + len(x)] = x.sum(axis=1, dtype=np.float64)
            for g, c in cols.items():
                each[g][a:a + len(x)] = x[:, c].sum(axis=1, dtype=np.float64) if c else 0.0
    out = {"q_net": _daily(t0, step, total * CFS, min_hours)}
    for g in groups:
        out[f"q_{g}"] = _daily(t0, step, each[g] * CFS, min_hours)
    return out


def ec_daily(qual_h5: Path, channels: list[int], min_hours: float) -> dict[int, dict[int, float]]:
    """Each channel's daily mean EC (the mean of its two ends) from QUAL's
    HDF5 output, read in one pass a block at a time; a channel QUAL does not
    write has none."""
    import h5py

    with h5py.File(qual_h5, "r") as f:
        consts = [x.decode().strip() for x in f["output/constituent_names"][:]]
        nums = [int(c) for c in f["output/channel_number"][:]]
        ds = f["output/channel concentration"]
        t0, step = tidefile_start(ds.attrs["start_time"][0]), interval_s(ds.attrs["interval"][0])
        have = [c for c in dict.fromkeys(int(c) for c in channels) if c in nums]
        if "ec" not in consts or not have:
            return {}
        k, cols = consts.index("ec"), [nums.index(c) for c in have]
        rows = ds.shape[0]
        vals = np.empty((rows, len(have)))
        for a in range(0, rows, BLOCK):
            x = ds[a:a + BLOCK, k, :, :]
            vals[a:a + len(x)] = x[:, cols, :].mean(axis=2, dtype=np.float64)
    return {c: _daily(t0, step, vals[:, j], min_hours) for j, c in enumerate(have)}


def read_run(run_dir: Path, cfg: dict) -> dict:
    """A finished DSM2 run's daily forcing and its stations' daily EC (the module's doc)."""
    from fdmr_plugins.dsm2 import history

    run_dir = Path(run_dir)
    mh = float(cfg.get("min_hours", 18))
    tf, ec = output.tidefile(run_dir), output.files(run_dir)["ec"]
    if not tf.exists() or not ec.exists():
        raise FileNotFoundError(f"{run_dir}: no tidefile or no QUAL EC output")
    series = qext_daily(tf, {g["id"]: g["names"] for g in cfg.get("flows", [])}, mh)
    chans = [cfg["sea"]["channel"]] + [r["channel"] for r in cfg["river"]] + [s["channel"] for s in cfg["station"]]
    daily_ec = ec_daily(ec, chans, mh)
    series["ec_sea"] = daily_ec.get(int(cfg["sea"]["channel"]), {})
    for r in cfg["river"]:
        series[f"ec_{r['id']}"] = daily_ec.get(int(r["channel"]), {})
    lv = history.channel_levels(tf, int(cfg["tide"]["channel"]))
    series["tide_range"] = {} if lv is None else _daily_range(*lv, mh)
    series["tide_mean"] = {} if lv is None else _daily(*lv, mh)
    targets = {s["site"]: daily_ec.get(int(s["channel"]), {}) for s in cfg["station"]}
    days = sorted(set(series["q_net"]) & set(series["ec_sea"]) & set(series["tide_range"]))
    if not days:
        raise ValueError(f"{run_dir}: no day has the flows, the sea's EC and the tide")
    days = list(range(days[0], days[-1] + 1))
    names = feature_names(cfg)
    F = {n: _filled([series.get(n, {}).get(d) for d in days]) for n in names}
    Y = {s: [_round(targets[s].get(d)) for d in days] for s in targets}
    return {"name": run_dir.name, "path": str(run_dir), "first_day": days[0], "days": len(days), "forcing": F, "ec": Y}


def _round(v: float | None) -> float | None:
    return None if v is None or not math.isfinite(v) else round(float(v), 3)


def _filled(xs: list[float | None]) -> list[float]:
    """A daily series with its gaps held from the day before (the first from the first value)."""
    first = next((x for x in xs if x is not None and math.isfinite(x)), 0.0)
    out, last = [], first
    for x in xs:
        if x is not None and math.isfinite(x):
            last = x
        out.append(round(float(last), 4))
    return out


def group_of(run: dict, groups: list[tuple[str, str]]) -> str:
    """A run's hold-out group: the first `--group NAME=GLOB` its path matches,
    else the year of its middle day."""
    for name, pat in groups:
        if fnmatch.fnmatch(run["path"], pat) or fnmatch.fnmatch(run["name"], pat):
            return name
    return iso(run["first_day"] + run["days"] // 2)[:4]


# --------------------------------------------------------------------------- the model


def antecedent(q: np.ndarray, beta: float, g0: float) -> np.ndarray:
    """Denton's antecedent outflow G at each day's end, from each day's Q
    (m3/s) held through the day: dG/dt = (Q - G) G / beta (beta in m3/s days),
    whose exact solution over a day with Q held is G1 = Q / (1 + (Q / G0 - 1) exp(-Q / beta))."""
    g = np.empty(len(q))
    G = max(float(g0), G_MIN)
    for i, Q in enumerate(q):
        if abs(Q) < 1e-6:
            G = G / (1.0 + G / beta)
        else:
            e = math.exp(min(-Q / beta, 700.0))
            G = Q / (1.0 + (Q / G - 1.0) * e)
        G = max(G, G_MIN)
        g[i] = G
    return g


def pulled(F: dict, cfg: dict, pull: float) -> np.ndarray:
    """The flow that pushes the salt back at a station: the net flow less
    `pull` times the withdrawals of the group emulator.toml `pull` names."""
    q = np.asarray(F["q_net"], dtype=float)
    g = cfg.get("pull")
    if g and f"q_{g}" in F:
        q = q - pull * np.abs(np.asarray(F[f"q_{g}"], dtype=float))
    return q


def station_ec(theta: np.ndarray, F: dict, cfg: dict, r0: float) -> np.ndarray:
    """One station's daily EC from the run's forcing F and its six numbers."""
    a, p, w, q, pull, beta = (float(x) for x in theta)
    Q = pulled(F, cfg, pull)
    g0 = max(float(np.mean(Q[: min(7, len(Q))])), G_MIN)
    G = antecedent(Q, beta, g0)
    r1, r2 = (np.asarray(F[f"ec_{r['id']}"], dtype=float) for r in cfg["river"][:2])
    river = w * r1 + (1.0 - w) * r2
    sea = np.maximum(np.asarray(F["ec_sea"], dtype=float), river)
    R = np.maximum(np.asarray(F["tide_range"], dtype=float), 1e-3) / r0
    frac = np.exp(-a * (G / G_SCALE) ** p * R ** (-q))
    return river + (sea - river) * frac


def _arrays(run: dict) -> dict:
    return {k: np.asarray(v, dtype=float) for k, v in run["forcing"].items()}


def fit_station(runs: list[dict], site: str, cfg: dict, r0: float) -> dict:
    """The six numbers of one station fitted to its EC in the given runs."""
    from scipy.optimize import least_squares

    spin = int(cfg.get("spinup_days", 21))
    data = []
    for run in runs:
        y = np.array([np.nan if v is None else v for v in run["ec"].get(site, [])], dtype=float)
        if y.size == 0:
            continue
        y[:spin] = np.nan
        ok = np.isfinite(y) & (y > 0)
        if ok.sum():
            data.append((_arrays(run), np.log(y), ok))
    n = sum(int(ok.sum()) for _, _, ok in data)
    if n < 10:
        return {"site": site, "days": n, "theta": None}

    def resid(theta):
        out = []
        for F, ly, ok in data:
            out.append(np.log(np.maximum(station_ec(theta, F, cfg, r0), 1e-3))[ok] - ly[ok])
        return np.concatenate(out)

    best = None
    for x0 in STARTS:
        r = least_squares(resid, np.clip(np.array(x0), LOWER, UPPER), bounds=(LOWER, UPPER), x_scale="jac", max_nfev=400)
        if best is None or r.cost < best.cost:
            best = r
    rms = float(np.sqrt(np.mean(best.fun**2)))
    return {"site": site, "days": n, "theta": [round(float(x), 6) for x in best.x], "log_rmse": round(rms, 4)}


def envelope(runs: list[dict], cfg: dict) -> dict:
    """Each input's range over the training days: min, max and the typical
    (5-95%) range; the outflow's trailing mean (`q_net_30`) beside its own."""
    names = feature_names(cfg) + [f"q_net_{TRAILING}"]
    vals: dict[str, list[float]] = {n: [] for n in names}
    for run in runs:
        F = _arrays(run)
        F[f"q_net_{TRAILING}"] = trailing(F["q_net"])
        for n in names:
            vals[n] += F[n].tolist()
    out = {}
    for n, v in vals.items():
        x = np.array(v, dtype=float)
        x = x[np.isfinite(x)]
        if x.size:
            lo, hi = np.percentile(x, ENVELOPE_PCT)
            # Rounded outward, so the training's own days are always inside.
            out[n] = {"min": math.floor(float(x.min()) * 1000) / 1000, "max": math.ceil(float(x.max()) * 1000) / 1000,
                      "p05": round(float(lo), 3), "p95": round(float(hi), 3)}
    return out


def trailing(q: np.ndarray, n: int = TRAILING) -> np.ndarray:
    c = np.cumsum(np.insert(np.asarray(q, dtype=float), 0, 0.0))
    k = np.arange(1, len(q) + 1)
    lo = np.maximum(k - n, 0)
    return (c[k] - c[lo]) / (k - lo)


ENVELOPE_INPUTS = ("q_net", f"q_net_{TRAILING}", "ec_sea", "tide_range")  # plus the pull group and the rivers' EC


def checked_inputs(cfg: dict) -> list[str]:
    return list(ENVELOPE_INPUTS) + ([f"q_{cfg['pull']}"] if cfg.get("pull") else []) + [f"ec_{r['id']}" for r in cfg["river"]]


def outside(F: dict, env: dict, cfg: dict, days: np.ndarray, typical: bool = False) -> list[dict]:
    """The inputs on the given days (a boolean mask) outside the envelope
    (its min-max, or with `typical` its 5-95% range)."""
    F = dict(F)
    F[f"q_net_{TRAILING}"] = trailing(F["q_net"])
    out = []
    for n in checked_inputs(cfg):
        if n not in env or n not in F:
            continue
        lo, hi = (env[n]["p05"], env[n]["p95"]) if typical else (env[n]["min"], env[n]["max"])
        x = np.asarray(F[n], dtype=float)
        bad = days & ((x < lo) | (x > hi))
        if bad.any():
            out.append({"input": n, "days": int(bad.sum()), "lowest": round(float(x[bad].min()), 3),
                        "highest": round(float(x[bad].max()), 3), "range": [lo, hi]})
    return out


def x2(ec_by_site: dict[str, np.ndarray], cfg: dict) -> list[float | None]:
    """X2 each day from the [x2] sites' EC (the sea's site from the sea's EC),
    placed as DWR's CX2 is: linear between the sites either side of the threshold."""
    xc = cfg.get("x2")
    if not xc:
        return []
    sites = sorted(xc["sites"], key=lambda s: s["km"])
    km = np.array([s["km"] for s in sites], dtype=float)
    n = len(next(iter(ec_by_site.values())))
    out = []
    for i in range(n):
        v = np.array([ec_by_site[s["site"]][i] if s["site"] in ec_by_site and ec_by_site[s["site"]][i] is not None
                      else np.nan for s in sites], dtype=float)
        k, _ = isohaline.crossing(km, v, float(xc["threshold"]))
        out.append(None if k is None else round(float(k), 2))
    return out


def train(runs: list[dict], cfg: dict) -> dict:
    """The emulator fitted to every given run: each station's numbers, the
    tide's reference range and the training envelope."""
    r0 = float(np.mean(np.concatenate([np.asarray(r["forcing"]["tide_range"], dtype=float) for r in runs])))
    fits = [fit_station(runs, s, cfg, r0) for s in stations(cfg)]
    return {"params": list(PARAMS), "tide_range_ref": round(r0, 4), "stations": fits, "envelope": envelope(runs, cfg),
            "runs": [{"name": r["name"], "group": r.get("group"), "first_day": iso(r["first_day"]), "days": r["days"]} for r in runs]}


def emulate(model: dict, F: dict, cfg: dict) -> dict[str, np.ndarray]:
    """Every fitted station's daily EC from a forcing."""
    F = {k: np.asarray(v, dtype=float) for k, v in F.items()}
    sea = F["ec_sea"]
    out = {cfg["sea"]["site"]: sea}
    for s in model["stations"]:
        if s["theta"] is not None:
            out[s["site"]] = station_ec(np.array(s["theta"]), F, cfg, model["tide_range_ref"])
    return out


# --------------------------------------------------------------------------- the hold-out check


def _scores(model_ec: list, emu_ec: list) -> dict:
    o = [np.nan if v is None else v for v in model_ec]
    m = [np.nan if v is None else v for v in emu_ec]
    n = int(np.sum(np.isfinite(o) & np.isfinite(m)))
    r = {"n": n}
    if n:
        r.update(rmse=measures.rmse(o, m), bias=measures.bias(o, m), nse=measures.nse(o, m), r=measures.correlation(o, m))
        r = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}
    return r


def _x2_scores(a: list, b: list) -> dict:
    both = [(x, y) for x, y in zip(a, b) if x is not None and y is not None]
    one = sum(1 for x, y in zip(a, b) if (x is None) != (y is None))
    out = {"n": len(both), "placed_by_one_only": one}
    if both:
        d = np.array([y - x for x, y in both])
        out.update(rmse_km=round(float(np.sqrt(np.mean(d**2))), 3), bias_km=round(float(d.mean()), 3),
                   largest_km=round(float(np.abs(d).max()), 3))
    return out


def evaluate(runs: list[dict], cfg: dict, trainer=train) -> dict:
    """Each group left out in turn: fitted on the rest, scored on it against
    the full model, typical days and extremes apart (the module's doc)."""
    groups = sorted({r["group"] for r in runs})
    spin = int(cfg.get("spinup_days", 21))
    held = []
    pooled: dict[str, dict[str, tuple[list, list]]] = {"typical": {}, "extremes": {}}
    x2_pool: dict[str, tuple[list, list]] = {"typical": ([], []), "extremes": ([], [])}
    for g in groups:
        rest = [r for r in runs if r["group"] != g]
        if not rest:
            continue
        model = trainer(rest, cfg)
        env = model["envelope"]
        out_g = {"group": g, "runs": [r["name"] for r in runs if r["group"] == g], "trained_on": sorted({r["group"] for r in rest}),
                 "stations": {}, "outside_envelope": []}
        for run in (r for r in runs if r["group"] == g):
            F = _arrays(run)
            emu = emulate(model, F, cfg)
            n = run["days"]
            scored = np.arange(n) >= spin
            typ = scored & ~_extreme(F, env, cfg)
            out_g["outside_envelope"] += [{**o, "run": run["name"]} for o in outside(F, env, cfg, scored)]
            for site, y in run["ec"].items():
                if site not in emu:
                    continue
                e = emu[site]
                for kind, mask in (("typical", typ), ("extremes", scored & ~typ)):
                    a, b = pooled[kind].setdefault(site, ([], []))
                    a += [y[i] for i in range(n) if mask[i]]
                    b += [float(e[i]) for i in range(n) if mask[i]]
            mx = x2({cfg["sea"]["site"]: run["forcing"]["ec_sea"], **run["ec"]}, cfg)
            ex = x2({k: v.tolist() for k, v in emu.items()}, cfg)
            for kind, mask in (("typical", typ), ("extremes", scored & ~typ)):
                x2_pool[kind][0].extend(mx[i] for i in range(n) if mask[i])
                x2_pool[kind][1].extend(ex[i] for i in range(n) if mask[i])
            for site in run["ec"]:
                if site in emu:
                    ys = [run["ec"][site][i] for i in range(n) if scored[i]]
                    es = [float(emu[site][i]) for i in range(n) if scored[i]]
                    prev = out_g["stations"].setdefault(site, ([], []))
                    prev[0].extend(ys)
                    prev[1].extend(es)
        out_g["stations"] = {s: _scores(a, b) for s, (a, b) in out_g["stations"].items()}
        held.append(out_g)
    return {
        "groups": groups, "held_out": held,
        "stations": {kind: {s: _scores(a, b) for s, (a, b) in d.items()} for kind, d in pooled.items()},
        "x2": {kind: _x2_scores(a, b) for kind, (a, b) in x2_pool.items()},
    }


def _extreme(F: dict, env: dict, cfg: dict) -> np.ndarray:
    """Days with any checked input beyond the training's typical (5-95%) range."""
    F = dict(F)
    F[f"q_net_{TRAILING}"] = trailing(F["q_net"])
    bad = np.zeros(len(F["q_net"]), dtype=bool)
    for n in checked_inputs(cfg):
        if n in env and n in F:
            x = np.asarray(F[n], dtype=float)
            bad |= (x < env[n]["p05"]) | (x > env[n]["p95"])
    return bad


# --------------------------------------------------------------------------- what-ifs


def flow_changes(cfg: dict, spec: dict, store=None, region_dir: Path | None = None) -> tuple[list[dict], list[dict]]:
    """A what-if's flow changes at the Delta's boundary, each {flow, add_m3s,
    from, to} (UTC s), and each edit's outcome. `changes` are given as they
    are; an editor `dam-release` edit is the release's change from what its
    gauge last measured (needs the store), reaching the Delta `travel_days`
    later (emulator.toml [[release]]). Anything else is for the full model."""
    from .scenario import stamp

    groups = {g["id"]: g for g in cfg.get("flows", [])}
    rel = {r["reach"]: r for r in cfg.get("release", [])}
    out, notes = [], []
    for c in spec.get("changes", []):
        if c.get("flow") not in groups:
            notes.append({"edit": f"{c.get('flow')}: {c.get('add_m3s')} m3/s", "made": False, "why": "no such flow group in emulator.toml"})
            continue
        out.append({"flow": c["flow"], "add_m3s": float(c["add_m3s"]), "from": stamp(c["from"]), "to": stamp(c["to"]) if c.get("to") else None})
        notes.append({"edit": f"{c['flow']}: {float(c['add_m3s']):+g} m3/s", "made": True})
    for e in spec.get("edits", []):
        label = f"{e.get('change')} {e.get('reach') or e.get('island') or e.get('site') or ''}".strip()
        if e.get("change") != "dam-release":
            notes.append({"edit": label, "made": False, "why": "not an emulator input: run the full model"})
            continue
        r = rel.get(e.get("reach"))
        if r is None:
            notes.append({"edit": label, "made": False, "why": "no [[release]] for this reach in emulator.toml"})
            continue
        base = _release_now(store, region_dir, e["reach"], stamp(e["from"])) if store is not None else None
        if base is None:
            notes.append({"edit": label, "made": False, "why": "the release's last measured flow is not known here"})
            continue
        lag = int(round(float(r["travel_days"]) * DAY))
        add = float(e["flow_m3s"]) - base
        out.append({"flow": r["flow"], "add_m3s": add, "from": stamp(e["from"]) + lag, "to": stamp(e["to"]) + lag if e.get("to") else None})
        notes.append({"edit": label, "made": True, "how": f"{add:+.0f} m3/s from {base:.0f} m3/s measured, reaching the Delta "
                                                          f"{r['travel_days']:g} days later, unchanged in size (a rough guide)"})
    return out, notes


def _release_now(store, region_dir: Path | None, reach: str, t: int) -> float | None:
    """The mean of a reach's release gauge over the day before `t` (m3/s)."""
    from .region import load_region

    if region_dir is None:
        return None
    g = next((g for g in load_region(region_dir).gauges_for(reach) if g.role == "release"), None)
    if g is None:
        return None
    end = min(t, (store.latest(g.source, g.site, g.parameter) or (t, t))[0] + 1)
    vals = [v.value for v in store.values(g.source, g.site, g.parameter, end - DAY, end, present=True)]
    return float(np.mean(vals)) if vals else None


def changed(F: dict, cfg: dict, first_day: int, changes: list[dict]) -> dict:
    """The forcing with the flow changes made. A change to a withdrawal group
    (kind "withdrawal") is more taken out; to any other, more coming in. Its
    days are those it covers by more than half."""
    kinds = {g["id"]: g.get("kind", "inflow") for g in cfg.get("flows", [])}
    G = {k: np.array(v, dtype=float) for k, v in F.items()}
    n = len(G["q_net"])
    days = first_day + np.arange(n)
    start = days * DAY + PST
    for c in changes:
        a, b = c["from"], c["to"] if c["to"] is not None else 2**62
        cover = (np.minimum(start + DAY, b) - np.maximum(start, a)) / DAY
        on = cover > 0.5
        sign = -1.0 if kinds[c["flow"]] == "withdrawal" else 1.0
        G["q_net"][on] += sign * c["add_m3s"]
        G[f"q_{c['flow']}"][on] += sign * c["add_m3s"]
    return G


def skill_of(skill: dict | None, cfg: dict) -> dict:
    """What the hold-out check (skill.json) says the emulator may answer:
    the stations at or above `min_nse` on typical days, the rest as low
    skill, and X2's typical error. Unscored, every station is low skill."""
    floor = float(cfg.get("min_nse", MIN_NSE))
    scored = (skill or {}).get("stations", {}).get("typical", {})
    named = {s["site"]: s.get("name", s["site"]) for s in cfg["station"]}
    good, low = {}, []
    for site in stations(cfg):
        sc = scored.get(site) or {}
        nse = sc.get("nse")
        if nse is not None and nse >= floor:
            good[site] = {"nse": nse, "rmse": sc.get("rmse")}
        else:
            low.append({"site": site, "name": named.get(site, site), "nse": nse})
    x2s = (skill or {}).get("x2", {}).get("typical", {})
    return {"scored": skill is not None, "min_nse": floor, "x2_rmse_km": x2s.get("rmse_km"), "stations": good, "low": low}


def predict(model: dict, base: dict, cfg: dict, changes: list[dict], skill: dict | None = None) -> dict:
    """A what-if on a baseline run: the full model's EC moved by the
    emulator's change at each station with the skill to answer (skill_of),
    X2 from it, and the envelope check of the changed days."""
    F = {k: np.asarray(v, dtype=float) for k, v in base["forcing"].items()}
    G = changed(F, cfg, base["first_day"], changes)
    e0, e1 = emulate(model, F, cfg), emulate(model, G, cfg)
    n = base["days"]
    touched = np.zeros(n, dtype=bool)
    for k in G:
        touched |= ~np.isclose(G[k], F[k])
    first = int(np.argmax(touched)) if touched.any() else n
    show = np.arange(n) >= max(first - 3, 0)
    sea_site = cfg["sea"]["site"]
    ec0 = {sea_site: base["forcing"]["ec_sea"], **base["ec"]}
    ec1 = {}
    for s, y in ec0.items():
        if s == sea_site:
            ec1[s] = list(y)
        elif s in e0:
            ec1[s] = [None if v is None else round(max(float(v) + float(e1[s][i] - e0[s][i]), 0.0), 1) for i, v in enumerate(y)]
    sk = skill_of(skill, cfg)
    low = {r["site"] for r in sk["low"]}
    x2_low = sorted(low & {x["site"] for x in cfg.get("x2", {}).get("sites", [])})
    x_base = x2(ec0, cfg)
    x_new = [None] * n if x2_low else x2(ec1, cfg)  # placed only from stations with the skill to answer
    env = model["envelope"]
    out_env = outside(G, env, cfg, touched)
    keep = [i for i in range(n) if show[i]]
    return {
        "run": base["name"], "days": [iso(base["first_day"] + i) for i in keep],
        "changed_days": int(touched.sum()),
        "stations": {s: {"model": [ec0[s][i] for i in keep], "whatif": [ec1[s][i] for i in keep]}
                     for s in ec1 if s != sea_site and s in sk["stations"]},
        "skill": {k: sk[k] for k in ("scored", "min_nse", "x2_rmse_km", "stations")},
        "low_skill": sk["low"], **({"x2_low_skill": x2_low} if x2_low else {}),
        "x2": {"model": [x_base[i] for i in keep], "whatif": [x_new[i] for i in keep]},
        "net_flow": {"model": [round(float(F["q_net"][i]), 1) for i in keep], "whatif": [round(float(G["q_net"][i]), 1) for i in keep]},
        "inside_envelope": not out_env, "outside_envelope": out_env,
        **({"defer": "the what-if takes the emulator outside what it was trained on: run the full model"} if out_env else {}),
    }


def baseline(run_dir: Path, cfg: dict, out: Path) -> dict:
    """A run's forcing and EC, read once and kept beside the model (baselines/<run>.json)."""
    keep = out / "baselines" / f"{Path(run_dir).name}.json"
    if keep.exists():
        return json.loads(keep.read_text(encoding="utf-8"))
    run = read_run(run_dir, cfg)
    keep.parent.mkdir(parents=True, exist_ok=True)
    for old in sorted(keep.parent.glob("*.json"))[:-3]:  # the newest few are enough
        old.unlink(missing_ok=True)
    keep.write_text(json.dumps(run, separators=(",", ":")), encoding="utf-8")
    return run


def read_skill(out: Path) -> dict | None:
    """The hold-out check's skill.json beside the model, if `evaluate` has run."""
    f = out / "skill.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None


def newest_run(runs_dir: Path) -> Path | None:
    """The newest finished run folder (one with QUAL's EC) in a runs folder."""
    done = [p for p in Path(runs_dir).iterdir() if p.is_dir() and output.files(p)["ec"].exists()] if Path(runs_dir).exists() else []
    return max(done, key=lambda p: p.name) if done else None


def quick(region_dir: Path, out: Path, runs_dir: Path, spec: dict, store=None) -> dict:
    """The what-ifs' endpoint's answer (fdmr_runner.whatif `POST /whatif/quick`)."""
    t = time.time()
    cfg = load(region_dir)
    if cfg is None:
        return {"error": "this region has no emulator"}
    mf = out / "model.json"
    if not mf.exists():
        return {"error": "the emulator has not been trained yet"}
    run = newest_run(runs_dir)
    if run is None:
        return {"error": "no finished Delta run to start from"}
    changes, notes = flow_changes(cfg, spec, store, region_dir)
    if not changes:
        return {"edits": notes, "error": "nothing in this what-if the emulator can answer: run the full model"}
    res = predict(json.loads(mf.read_text(encoding="utf-8")), baseline(run, cfg, out), cfg, changes, read_skill(out))
    return {"edits": notes, **res, "seconds": round(time.time() - t, 2),
            "note": "the emulator's rough answer, not the model's: the full run is the answer to trust"}


# --------------------------------------------------------------------------- the command line


def _write(path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, separators=(",", ":")), encoding="utf-8")
    tmp.replace(path)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("action", choices=["build", "train", "evaluate", "predict"])
    ap.add_argument("region")
    ap.add_argument("out")
    ap.add_argument("rest", nargs="*", help="build: run folders; predict: the what-if (JSON file)")
    ap.add_argument("--group", action="append", default=[], help="build: NAME=GLOB puts matching runs in a hold-out group")
    ap.add_argument("--drop", action="append", default=[], metavar="NAME", help="build: remove a run by exact name, even if its folder is supplied; repeat for more runs")
    ap.add_argument("--publish", help="evaluate: also write the skill to this folder as emulator.json (the validation page's)")
    ap.add_argument("--run", help="predict: the baseline run folder")
    ap.add_argument("--runs", help="predict: a runs folder whose newest finished run is the baseline")
    ap.add_argument("--store", help="predict: the measurement store, for a dam release's last measured flow")
    a = ap.parse_args(argv)
    if a.drop and a.action != "build":
        ap.error("--drop is only available for build")
    region, out = Path(a.region), Path(a.out)
    cfg = load(region)
    if cfg is None:
        print(f"no emulator.toml in {region}")
        return 1
    t = time.time()
    if a.action == "build":
        groups = [tuple(g.split("=", 1)) for g in a.group]
        training = out / "training.json"
        saved = json.loads(training.read_text(encoding="utf-8"))["runs"] if training.exists() else []
        drop = set(a.drop)
        by_name = {r["name"]: r for r in saved if r["name"] not in drop}
        refreshed, problems = set(), []
        for name in sorted(drop):
            print(f"{name}: dropped (excluded from this build)", flush=True)
        for d in a.rest:
            if Path(d).name in drop:
                continue
            try:
                r = read_run(Path(d), cfg)
            except (OSError, ValueError, KeyError) as e:
                problems.append({"run": d, "error": f"{type(e).__name__}: {e}"[:300]})
                print(f"{d}: left out ({type(e).__name__}: {e})", flush=True)
                continue
            r["group"] = group_of(r, groups)
            by_name[r["name"]] = r
            refreshed.add(r["name"])
            print(f"{d}: {r['days']} days from {iso(r['first_day'])}, group {r['group']} ({time.time() - t:.0f} s)", flush=True)
        runs = list(by_name.values())
        for r in runs:
            if r["name"] not in refreshed:
                print(f"{r['name']}: kept from training.json ({r['days']} days, group {r['group']}; not reread)", flush=True)
        _write(out / "training.json", {"generated": int(time.time()), "features": feature_names(cfg), "stations": stations(cfg),
                                       "runs": runs, "left_out": problems})
        print(f"training set: {len(runs)} runs, {sum(r['days'] for r in runs)} days, {time.time() - t:.0f} s")
        return 0 if runs else 1
    if a.action in ("train", "evaluate"):
        runs = json.loads((out / "training.json").read_text(encoding="utf-8"))["runs"]
        if a.action == "train":
            m = train(runs, cfg)
            m["generated"] = int(time.time())
            _write(out / "model.json", m)
            for s in m["stations"]:
                print(f"{s['site']:6s} {s['days']:5d} days  log-RMS {s.get('log_rmse')}  {s['theta']}")
            print(f"trained in {time.time() - t:.0f} s")
            return 0
        sk = evaluate(runs, cfg)
        model = json.loads((out / "model.json").read_text(encoding="utf-8")) if (out / "model.json").exists() else train(runs, cfg)
        sk.update(generated=int(time.time()), envelope=model["envelope"], training=model["runs"],
                  stations_named={s["site"]: s.get("name", s["site"]) for s in cfg["station"]},
                  x2_threshold=cfg.get("x2", {}).get("threshold"), seconds=round(time.time() - t, 1))
        _write(out / "skill.json", sk)
        if a.publish:
            _write(Path(a.publish) / "emulator.json", sk)
        for kind in ("typical", "extremes"):
            print(kind, json.dumps(sk["x2"][kind]))
            for s, v in sk["stations"][kind].items():
                print(f"  {s:6s} {json.dumps(v)}")
        return 0
    if not a.rest:
        print("predict needs the what-if (a JSON file)")
        return 1
    spec = json.loads(Path(a.rest[0]).read_text(encoding="utf-8"))
    store = None
    if a.store:
        from fdmr_store import Store

        store = Store(a.store)
    if a.run:
        changes, notes = flow_changes(cfg, spec, store, region)
        res = {"edits": notes, **predict(json.loads((out / "model.json").read_text(encoding="utf-8")),
                                          baseline(Path(a.run), cfg, out), cfg, changes, read_skill(out))}
    else:
        res = quick(region, out, Path(a.runs or "."), spec, store)
    print(json.dumps(res, indent=1))
    return 0 if "error" not in res else 1


if __name__ == "__main__":
    sys.exit(main())
