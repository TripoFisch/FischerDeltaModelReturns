"""The model's temperature and salinity against the fish surveys' own
readings at each tow's place and hour (#184). Recorded and scored, never
tuned to: nothing here changes the model or feeds a correction.

Runs on the runner, where the published cycles and the nightly hindcasts
are kept, from the observation table that observations.py makes elsewhere
(survey_wq_obs.csv.gz). For each reading:
- the cycles whose reach has the reading's day are its candidates; the one
  chosen is the first made at or after the reading's time (so the reading's
  hour is in that cycle's past: its analysis, live or hindcast), or failing
  that the last made before it (then a forecast, its lead in hours kept);
- the reach is the reading's own (the importers' areas.toml); its element is
  the nearest node (a mesh) or channel (a network, a river) within --near-m;
- the value is that element's at the nearest published step: the Bay's
  surface or bottom layer (<day>.layers.fdf, the top and bed thirds) for a
  surface or bottom reading where the cycle has layers, else the depth
  mean (<day>.quality.fdf). A river publishes no salinity: its readings are
  scored for temperature only.

Scored with the standard measures (fdmr_plugins.measures; the error is
modelled less observed) by reach, quantity and position, by survey and by
area, live and hindcast apart.

usage (on the runner, PYTHONPATH at a checkout's python/):
  compare.py OBS ROOT [ROOT ...] [--near-m 1500] [--json OUT] [--pairs OUT.csv]

ROOT is searched for cycles (each folder with an index.json; what-ifs and
validation folders skipped): the published cycles and the hindcasts, and
historical.py's windows of DWR's historical inputs (kind "historical").
"""

from __future__ import annotations

import argparse
import csv
import gzip
import json
import math
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "python"))
from fdmr_plugins import measures  # noqa: E402

SKIP = {"whatif", "validation", "nightly", "current"}  # current: a link to the newest cycle
QUANTITIES = {"temperature_c": "temperature", "salinity_psu": "salinity"}
MEASURES = ("n", "bias", "rmse", "crmse", "correlation", "nse", "kge", "willmott")


def utc(s: str) -> int:
    return int(datetime.strptime(s, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc).timestamp())


def read_obs(path: Path) -> list[dict]:
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def cycles(roots: list[Path]) -> list[dict]:
    """Every cycle under the roots: its folder, time, kind and reaches' days."""
    out, seen = [], set()
    for root in roots:
        for p in sorted(root.rglob("index.json")):
            if SKIP & set(p.relative_to(root).parts) or p.parent.resolve() in seen:
                continue
            seen.add(p.parent.resolve())
            try:
                ix = json.loads(p.read_text(encoding="utf-8"))
                now = utc(ix["now"])
            except (ValueError, KeyError, OSError):
                continue
            days = {r["id"]: set(r.get("time", {}).get("days", []) or ix.get("time", {}).get("days", [])) for r in ix.get("reaches", [])}
            layered = {r["id"] for r in ix.get("reaches", []) if r.get("layered")}
            kind = ix.get("run_kind") or ("hindcast" if ix.get("hindcast") else "live")  # "historical": historical.py's windows
            out.append({"dir": p.parent, "now": now, "kind": kind, "days": days,
                        "layered": layered, "cycle": ix.get("cycle", "")})
    return sorted(out, key=lambda c: c["now"])


def choose(cands: list[dict], t: int) -> dict | None:
    after = [c for c in cands if c["now"] >= t]
    if after:
        return min(after, key=lambda c: c["now"])
    return max(cands, key=lambda c: c["now"]) if cands else None


class Geometry:
    """A reach's elements' places: nodes (a mesh) or short lines (a network, a river)."""

    def __init__(self, path: Path):
        d = json.loads(path.read_text(encoding="utf-8"))
        if "lon" in d and "lat" in d:
            self.kind = "nodes"
            self.x, self.y = np.asarray(d["lon"], float), np.asarray(d["lat"], float)
        else:
            self.kind = "lines"
            seg, el = [], []
            for i, line in enumerate(d["lines"]):
                for a, b in zip(line, line[1:]):
                    seg.append([*a, *b])
                    el.append(i)
                if len(line) == 1:
                    seg.append([*line[0], *line[0]])
                    el.append(i)
            self.seg, self.el = np.asarray(seg, float), np.asarray(el, int)

    def nearest(self, lon: float, lat: float) -> tuple[int, float]:
        kx, ky = 111_320.0 * math.cos(math.radians(lat)), 110_540.0
        if self.kind == "nodes":
            d = np.hypot((self.x - lon) * kx, (self.y - lat) * ky)
            i = int(np.argmin(d))
            return i, float(d[i])
        ax, ay = (self.seg[:, 0] - lon) * kx, (self.seg[:, 1] - lat) * ky
        bx, by = (self.seg[:, 2] - lon) * kx, (self.seg[:, 3] - lat) * ky
        dx, dy = bx - ax, by - ay
        L = dx * dx + dy * dy
        t = np.where(L > 0, np.clip(-(ax * dx + ay * dy) / np.where(L > 0, L, 1), 0, 1), 0)
        d = np.hypot(ax + t * dx, ay + t * dy)
        j = int(np.argmin(d))
        return int(self.el[j]), float(d[j])


class Fields:
    """Field files read once each: {(file): (t0, step, steps, layers, n, {name: array})}."""

    def __init__(self):
        import fdmr_py

        self.read = fdmr_py.read_field_file
        self.cache: dict[Path, tuple | None] = {}

    def get(self, path: Path):
        if path not in self.cache:
            if not path.exists():
                self.cache[path] = None
            else:
                _, _, n, layers, steps, t0, step, flds = self.read(str(path))
                self.cache[path] = (t0, step, steps, layers, n,
                                    {name: np.asarray(v, dtype=float).reshape(steps, layers, n) for name, _, v in flds})
            if len(self.cache) > 32:  # keep memory bounded (a Bay day is tens of MB as floats)
                self.cache.pop(next(iter(self.cache)))
        return self.cache[path]

    def value(self, path: Path, field: str, t: int, element: int, layer: int) -> tuple[float | None, int | None]:
        f = self.get(path)
        if f is None or field not in f[5]:
            return None, None
        t0, step, steps = f[0], f[1], f[2]
        k = int(round((t - t0) / step))
        if not 0 <= k < steps or abs(t - (t0 + k * step)) > max(step, 1800):
            return None, None
        layer = layer if layer >= 0 else f[3] - 1
        v = f[5][field][k, layer, element]
        return (float(v) if np.isfinite(v) else None), abs(t - (t0 + k * step))


def pairs(obs: list[dict], cyc: list[dict], near_m: float) -> tuple[list[dict], dict]:
    fields, geoms = Fields(), {}
    by_reach_day: dict[tuple, list] = defaultdict(list)
    for c in cyc:
        for r, ds in c["days"].items():
            for d in ds:
                by_reach_day[(r, d)].append(c)
    out, why = [], defaultdict(int)
    for o in obs:
        reaches = [r for r in o["reach"].split("|") if r]
        t = utc(o["time_utc"])
        day = o["time_utc"][:10]
        done, reason = False, ""
        for reach in reaches:
            c = choose(by_reach_day.get((reach, day), []), t)
            if c is None:
                continue
            gp = c["dir"] / "geometry" / f"{reach}.json"
            if gp not in geoms:
                geoms[gp] = Geometry(gp) if gp.exists() else None
            g = geoms[gp]
            if g is None:
                continue
            el, dist = g.nearest(float(o["lon"]), float(o["lat"]))
            if dist > near_m:
                reason = "farther than --near-m from the reach"
                continue
            layered = reach in c["layered"] and o["position"] in ("surface", "bottom")
            for col, field in QUANTITIES.items():
                if o.get(col) in ("", None):
                    continue
                if layered:
                    v, dt = fields.value(c["dir"] / reach / f"{day}.layers.fdf", field, t, el, 0 if o["position"] == "surface" else -1)
                    layer = o["position"]
                else:
                    v, dt = fields.value(c["dir"] / reach / f"{day}.quality.fdf", field, t, el, 0)
                    layer = "depth mean"
                if v is None:
                    reason = reason or f"no {field} in the cycle at that hour"
                    continue
                out.append({"survey": o["survey"], "sample_id": o["sample_id"], "station": o["station"], "area": o["area"],
                            "reach": reach, "time_utc": o["time_utc"], "position": o["position"], "model_layer": layer,
                            "quantity": field, "observed": float(o[col]), "modelled": v, "distance_m": round(dist),
                            "step_offset_s": dt, "cycle": c["cycle"], "kind": c["kind"], "lead_h": round((t - c["now"]) / 3600, 1)})
                done = True
            if done:
                break
        if not done:
            why[reason or "no cycle with the reach on that day"] += 1
    return out, dict(why)


def score(ps: list[dict]) -> dict:
    s = measures.standard([p["observed"] for p in ps], [p["modelled"] for p in ps])
    out = {k: (round(s[k], 4) if isinstance(s.get(k), float) else s.get(k)) for k in (*MEASURES, "observed_mean", "modelled_mean")}
    # r squared, the measure MacWilliams et al. 2016 give for the same comparison (ref:macwilliams2016)
    out["r2"] = round(s["correlation"] ** 2, 4) if isinstance(s.get("correlation"), float) else None
    return out


def summary(ps: list[dict], obs: list[dict], cyc: list[dict], why: dict, near_m: float) -> dict:
    groups: dict[str, dict[tuple, list]] = {"by_reach": defaultdict(list), "by_survey": defaultdict(list), "by_area": defaultdict(list)}
    for p in ps:
        base = (p["kind"], p["quantity"], p["position"], p["model_layer"])
        groups["by_reach"][(*base, p["reach"])].append(p)
        groups["by_survey"][(*base, p["survey"])].append(p)
        groups["by_area"][(*base, p["area"])].append(p)
    out = {"made": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "by": "tools/validation/survey_wq/compare.py",
           "near_m": near_m, "readings": len(obs),
           "readings_period": [min(o["time_utc"] for o in obs)[:10], max(o["time_utc"] for o in obs)[:10]] if obs else None,
           "cycles": len(cyc), "kinds": sorted({c["kind"] for c in cyc}),
           # the days the cycles hold (a historical window's are long before its "now")
           "cycles_period": [min(d for c in cyc for ds in c["days"].values() for d in ds),
                             max(d for c in cyc for ds in c["days"].values() for d in ds)] if any(c["days"] for c in cyc) else None,
           "pairs": len(ps), "unpaired": why}
    for name, g in groups.items():
        out[name] = [{"kind": k[0], "quantity": k[1], "position": k[2], "model_layer": k[3], name[3:]: k[4], **score(v)}
                     for k, v in sorted(g.items())]
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("obs", type=Path)
    ap.add_argument("roots", type=Path, nargs="+")
    ap.add_argument("--near-m", type=float, default=1500.0)
    ap.add_argument("--json", type=Path, default=HERE / "results.json")
    ap.add_argument("--pairs", type=Path)
    a = ap.parse_args(argv)
    obs = read_obs(a.obs)
    cyc = cycles(a.roots)
    held = {d for c in cyc for ds in c["days"].values() for d in ds}  # the days some cycle holds
    obs_in = [o for o in obs if o["time_utc"][:10] in held]
    ps, why = pairs(obs_in, cyc, a.near_m)
    res = summary(ps, obs_in, cyc, why, a.near_m)
    res["readings_all"] = len(obs)
    a.json.write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")
    if a.pairs:
        with open(a.pairs, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(ps[0]) if ps else ["survey"], lineterminator="\n")
            w.writeheader()
            w.writerows(ps)
    print(f"{len(cyc)} cycles {res['cycles_period']}; {len(obs)} readings, {len(obs_in)} in the cycles' period; "
          f"{len(ps)} pairs; unpaired {why}; wrote {a.json}")
    for r in res["by_reach"]:
        print(f"  {r['kind']:8} {r['quantity']:11} {r['position']:7} ({r['model_layer']}) {r['reach']:8} n={r['n']} "
              f"bias={r['bias']} rmse={r['rmse']} r={r['correlation']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
