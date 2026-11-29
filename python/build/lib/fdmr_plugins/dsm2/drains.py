"""Salt balance where the land drains back into the channels (#43).

DWR's inputs balance the water each land unit takes and returns: island
water use and managed wetlands' channel depletion, as a diversion, seepage
and a drain at each of its nodes (`dicu_div_N`, `dicu_seep_N`,
`dicu_drain_N`). They do not balance the salt. Each drain's salinity is a
fixed seasonal cycle (`DICUFILE_ECE`, `SMCDFILEEC`), whatever the water the
unit took in. So a marsh that diverts slough water at 10 mS/cm can return it
at 1 mS/cm.

Rath, Hutton and Roy (2025, section 3.3, ref:rath2025salt) set the drains'
salinity by passes so that, over each six-month window, the salt the land
side returns equals the salt it took: after a run, the salt taken (diversion
and seepage times the channels' salinity) over the salt returned (drainage
times the drain's salinity) scales the drain's salinity for the next run.
Four passes brought their subregions near balance.

They balanced five subregions of the inner Delta, with a deficit shared
evenly among each one's nodes and a convergence factor of 0.95 to 1.3. Here
each node's land unit is balanced on its own, with no factor: a rule with no
region's own grouping in it, applied wherever DWR's inputs have a drain. That
difference is an assumption, listed as one.
"""

from __future__ import annotations

import calendar
import shutil
import time
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from . import dss, inp, output
from .fields import interval_s, tidefile_start

DAY = 86_400
PST = 8 * 3600  # DWR's series are in PST
WINDOW_MONTHS = 6  # Rath et al.'s salt-balance window (section 3.3)
DRAIN_FILES = ("DICUFILE_ECE", "SMCDFILEEC")  # the config settings naming the drains' salinity files


def windows(start: int, end: int) -> list[tuple[int, int]]:
    """Six-month windows, from 1 January and 1 July (PST), clipped to [start, end)."""
    y = time.gmtime(start - PST).tm_year
    edges = []
    for yr in range(y - 1, time.gmtime(end - PST).tm_year + 2):
        for m in (1, 1 + WINDOW_MONTHS):
            edges.append(calendar.timegm((yr, m, 1, 0, 0, 0)) + PST)
    out = []
    for a, b in zip(edges, edges[1:]):
        a2, b2 = max(a, start), min(b, end)
        a2 += -(a2 - PST) % DAY  # whole PST days, as DWR's daily series are
        b2 -= (b2 - PST) % DAY
        if b2 > a2:
            out.append((a2, b2))
    return out


@dataclass
class Pass:
    """One pass's balance: per node, per window, salt taken over salt returned."""

    ratios: dict = field(default_factory=dict)  # node: [(window start, end, ratio)]
    drain_ec: dict = field(default_factory=dict)  # node: mean drain EC used in the run, uS/cm


def _node_ec(h5q: Path, tidefile: Path) -> tuple[dict, int, int, object]:
    """Each node's channel ends in QUAL's output, and its EC dataset's time base."""
    import h5py

    q = h5py.File(h5q, "r")
    cc = q["output/channel concentration"]
    t0, dt = tidefile_start(cc.attrs["start_time"][0]), interval_s(cc.attrs["interval"][0])
    numbers = [int(x) for x in q["output/channel_number"][:]]
    k_of = {c: k for k, c in enumerate(numbers)}
    ends: dict = {}
    with h5py.File(tidefile, "r") as h:
        for r in h["hydro/input/channel"][:]:
            c = int(r["chan_no"])
            if c in k_of:
                ends.setdefault(int(r["upnode"]), []).append((k_of[c], 0))
                ends.setdefault(int(r["downnode"]), []).append((k_of[c], 1))
    return ends, t0, dt, q


def _drain_paths(h5q: Path) -> dict:
    """Each drain's salinity series: node -> (file, DSS path), from QUAL's input echo."""
    import h5py

    out = {}
    with h5py.File(h5q, "r") as q:
        for x in q["input/node_concentration"][:]:
            name = x["name"].decode().strip()
            if name.startswith("dicu_drain_") and name.rsplit("_", 1)[1].isdigit():
                out[int(x["node_no"])] = (x["file"].decode().strip(), x["path"].decode().strip())
    return out


def balance(run_dir: Path, tool: str, start: int, end: int) -> Pass:
    """Salt taken over salt returned, per land unit (node) and window, from a
    finished run: HYDRO's tidefile and QUAL's EC output."""
    import h5py

    tf, h5q = output.tidefile(run_dir), output.files(run_dir)["ec"]
    ends, tq0, dtq, q = _node_ec(h5q, tf)
    paths = _drain_paths(h5q)
    d = dss.Dss(tool)
    res = Pass()
    with h5py.File(tf, "r") as h, q:
        names = [x["name"].decode().strip() for x in h["hydro/geometry/qext"][:]]
        col = {n: i for i, n in enumerate(names)}
        qf = h["hydro/data/qext flow"]
        th0, dth = tidefile_start(qf.attrs["start_time"][0]), interval_s(qf.attrs["interval"][0])
        cc = q["output/channel concentration"]
        for a, b in windows(max(start, th0, tq0), end):
            ia, ib = (a - th0) // dth, (b - th0) // dth
            ja, jb = (a - tq0) // dtq, (b - tq0) // dtq
            if ia < 0 or ja < 0 or ib > qf.shape[0] or jb > cc.shape[0] or ib - ia < 2:
                continue
            flows = qf[ia:ib, :].astype(float)
            ec = cc[ja:jb, 0, :, :].astype(float)
            per = max(1, dtq // dth)
            days = (b - a) // DAY
            for node, (file, path) in paths.items():
                drain, div, seep = col.get(f"dicu_drain_{node}"), col.get(f"dicu_div_{node}"), col.get(f"dicu_seep_{node}")
                if drain is None or node not in ends or (div is None and seep is None):
                    continue
                n = min(flows.shape[0], (jb - ja) * per)
                chan = np.repeat(np.mean([ec[:, k, e] for k, e in ends[node]], axis=0), per)[:n]
                taken = -sum(flows[:n, c] for c in (div, seep) if c is not None)  # HYDRO: into the node is positive
                vals, _, _ = d.read(file, path, a, days)
                de = np.array([np.nan if v is None else v for v in vals], dtype=float)
                de = np.repeat(de, DAY // dth)[:n]
                salt_taken = float(np.nansum(np.clip(taken, 0, None) * chan))
                salt_back = float(np.nansum(np.clip(flows[:n, drain], 0, None) * de))
                if salt_back > 0 and salt_taken > 0:
                    res.ratios.setdefault(node, []).append((a, b, salt_taken / salt_back))
                    res.drain_ec[node] = float(np.nanmean(de))
    return res


def own_files(run_dir: Path, config: Path) -> dict:
    """The run's own copies of the drains' salinity files, set in its config:
    {original file: copy}."""
    text = config.read_text(encoding="utf-8")
    env = inp.envvars(text)
    new, copies = {}, {}
    for key in DRAIN_FILES:
        if key not in env:
            continue
        src = Path(inp.expand(env[key], env))
        dst = run_dir / f"drains_{key.lower()}.dss"
        if not dst.exists():
            shutil.copyfile(src, dst)
        new[key] = str(dst)
        copies[str(src)] = str(dst)
    config.write_text(inp.set_envvars(text, new), encoding="utf-8")
    return copies


def apply(p: Pass, run_dir: Path, tool: str, h5q: Path, span: tuple[int, int]) -> int:
    """Scale each drain's salinity in each window by its ratio, in the run's
    own files (own_files must have been called first). Each series is read
    whole over `span` (the run, with days to spare either side: DSS keeps a
    path's years together, so the path is deleted and written afresh), scaled
    inside the windows, and read back. Returns the series changed."""
    d = dss.Dss(tool)
    paths = _drain_paths(h5q)
    changed = 0
    for node, wins in p.ratios.items():
        file, path = paths[node]
        if not Path(file).is_relative_to(run_dir):  # QUAL read DWR's own file: use the run's copy of it
            key = "smcdfileec" if "smcd" in Path(file).name.lower() else "dicufile_ece"
            file = str(run_dir / f"drains_{key}.dss")
        a0, b0 = span
        n = (b0 - a0) // DAY
        vals, units, kind = d.read(file, path, a0, n)
        new = list(vals)
        for a, b, r in wins:
            for i in range(max(0, (a - a0) // DAY), min(n, (b - a0) // DAY)):
                if new[i] is not None:
                    new[i] = new[i] * r
        d.delete(file, path)
        d.write(file, path, a0, new, units or "UMHOS/CM", kind or "PER-AVER")
        back, _, _ = d.read(file, path, a0, n)
        if any((x is None) != (y is None) or (x is not None and abs(x - y) > 1e-3 * max(1.0, abs(y))) for x, y in zip(back, new)):
            raise RuntimeError(f"{path} in {file}: does not read back as written")
        changed += 1
    return changed


def summary(p: Pass) -> dict:
    r = [x[2] for w in p.ratios.values() for x in w]
    if not r:
        return {"nodes": 0}
    return {"nodes": len(p.ratios), "ratio_median": round(float(np.median(r)), 3),
            "ratio_10_90": [round(float(np.percentile(r, 10)), 3), round(float(np.percentile(r, 90)), 3)]}
