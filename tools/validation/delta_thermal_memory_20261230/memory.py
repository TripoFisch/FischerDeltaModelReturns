"""Cross-region initialization. The runner reads no thermometer observation after issue."""

import hashlib
import json
import pickle
import sqlite3
import sys
from pathlib import Path

import numpy as np
from fdmr_plugins.dsm2 import operated_quality as oq
from fdmr_plugins.river_routing.heat import RHO_CP
from fdmr_plugins.transport.assimilate import snapshot
from fdmr_runner import delta

ROOT = Path.cwd()
ARCHIVE = "5fe13ba5f3590d169d702021c0195232bdf259c5934d1cb12b9cd2489c0c11da"
REF = ROOT / "tools/validation/delta_quality_paths_20261230/wired.json"
GROUPS = (("MAL", "RVB", "BDL"), ("HOL", "OH4", "TRN"))
SITES = GROUPS[0] + GROUPS[1]
PROBE = 10.0
DAY = 86400
STEP = 900


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_case(work, key):
    ref = json.loads(REF.read_bytes())[key]
    folder = work if key == "11-19" else work / key
    source = folder / "wired" / oq.INPUT
    if digest(source) != ref["checks"]["operated_quality"]["inputs_sha256"] or not ref["heat_exact"]:
        raise ValueError("Control inputs changed")
    # Only trusted files freshly reconstructed by the earlier water/catalog scripts.
    with (folder / "network.pickle").open("rb") as stream:
        cache = hashlib.file_digest(stream, "sha256").hexdigest()
        if "Private cache " + cache not in (folder / "water.log").read_text():
            raise ValueError("Water digest mismatch")
        stream.seek(0)
        grid, water, ch, z = pickle.load(stream)
    data = json.loads(source.read_bytes())
    assert data["issue"] == ref["origin"]
    cfg = delta.load(ROOT / "regions/sf-bay-delta")
    clock = oq.clock_of(grid, water)
    assert clock[1] - clock[0] == 300 and clock[0] < data["issue"] < clock[-1]
    assert not any(s["forecast"] for s in data["weather_support"].values())
    return (ref, cache, cfg, data, grid, water, oq.surface_exchange.sections(ch, z, water), clock)


def readings(db, site, lo, hi):
    query = """SELECT o.t, o.value, o.qualifier, s.unit, o.fetched_at
               FROM obs o JOIN series s ON s.id=o.series_id
               WHERE s.source='cdec' AND s.site=? AND s.parameter='water_temperature'
               AND o.t BETWEEN ? AND ? ORDER BY o.t"""
    values = {}
    for t, v, quality, unit, fetched in db.execute(query, (site, int(lo), int(hi))):
        if unit != "degC":
            raise ValueError("Units")
        if not quality and v is not None and -2 <= v <= 45 and t % STEP == 0:
            values[t] = (v, fetched)
    return values


def pass_water(case, start, end, state=None, probe=False, layer=None):
    _, _, cfg, data, g, w, sections, clock = case
    src, initial, surface = oq.forcing(data, cfg, "temperature", g, clock)
    if not isinstance(surface, oq.surface_exchange.MissingWeather):
        raise TypeError("Expected the missing-weather branch")
    if layer is not None:
        if probe:
            raise ValueError("Cannot combine a probe with a bed trial")
        surface = layer(surface, initial)
    if probe:
        if clock[end] != data["issue"]:
            raise ValueError("Probing is restricted to warm-up")
        normal = surface.flux
        surface.flux = lambda *args: normal(*args) + PROBE
    if (clock[start] % STEP and start != 1) or clock[end] % STEP:
        raise ValueError("Wrong restart clock")
    fields = np.full(
        ((end - start) // 3 + 1 if start != 1 else end // 3 + 1, len(g.channel_ids)), initial, np.float32
    )

    def collect(i, tr, flow, *_):
        surface.step(i, tr, sections, flow, g.dt)
        if not np.isfinite(tr.c).all() or (tr.c.min() < -2 or tr.c.max() > 45):
            raise ValueError("Unsupported temperature")
        if i % 3 == 0:
            held = np.bincount(g.net.channel_of, tr.v)
            assert np.min(held) > 0
            fields[(i - start // 3 * 3) // 3] = np.bincount(g.net.channel_of, tr.v * tr.c) / held

    _, _, result, check = oq.qd.run(
        w,
        src,
        g,
        start,
        end,
        [],
        initial,
        every=w.records,
        concentration_unit="degC",
        tally=collect,
        start=state,
    )
    residual = check["unaccounted"] - surface.transferred
    scale = max(abs(check["mass_start"]) + abs(check["in"]) + abs(surface.transferred), 1.0)
    relative = abs(residual) / scale
    if not np.isfinite(relative) or relative > 1e-7:
        raise ValueError("Heat accounting failed")
    summary = {
        "relative_error": relative,
        "exchange_J": surface.transferred * RHO_CP,
        "start": check["mass_start"],
        "end": check["mass_end"],
        "residual": residual,
    }
    return fields, result, summary


def donor(rows, origin, model, raised=None):
    ts = np.array(sorted(rows), dtype=np.int64)
    info = {"n": ts.size, "later_retrievals": sum(f > origin for v, f in rows.values())}
    if len(ts) < 48 or ts[-1] < origin - 4 * 3600 or ts[-1] - ts[0] < 16 * 3600:
        return dict(**info, skipped="insufficient history")
    if ts[-1] > origin or ts[0] < origin - 25 * 3600 or np.any(ts % STEP):
        raise ValueError("Leakage or misaligned history")
    ids = (ts - origin) // STEP + len(model) - 1
    truth = np.array([rows[t][0] for t in ts])
    delta_t = float(np.mean(truth - model[ids]))
    if raised is not None:
        info["response"] = float(np.mean(raised[ids].astype(float) - model[ids]))
    return dict(**info, first=int(ts[0]), last=int(ts[-1]), difference=delta_t)


def stores(tr):
    return [(tr.c, tr.v), (tr.cp, tr.vp), *zip(tr.cb, tr.vb, strict=True)]


def initialize(control, raised, donors, mode):
    if mode not in ("A", "B", "C"):
        raise ValueError("Unknown analysis rule")
    vals = [
        d["difference"] if mode == "B" else d["difference"] / d["response"]
        for d in donors
        if "difference" in d and (mode == "B" or d["response"] >= 0.01)
    ]
    if len(vals) < 2:
        return None, {"skipped": "too few donors"}
    coefficient = float(np.median(vals)) * (0.5 if mode == "C" else 1.0)
    tr = snapshot(control)
    added, peak = 0.0, 0.0
    for (c, v), (p, pv) in zip(stores(tr), stores(raised), strict=True):
        assert np.array_equal(v, pv)
        change = np.where(v > 0, coefficient if mode == "B" else coefficient * (p - c), 0.0)
        peak = max(peak, float(np.max(np.abs(change), initial=0.0)))
        added += float(change @ v)
        c += change
    info = {"coefficient": coefficient, "peak": peak, "donors": len(vals)}
    if peak > 3.0 or any(
        not np.isfinite(c).all() or np.any((v > 0) & ((c < -2) | (c > 45))) for c, v in stores(tr)
    ):
        return None, dict(**info, skipped="safety limit")
    discrepancy = tr.mass() - control.mass() - added
    rel = abs(discrepancy) / max(abs(control.mass()), 1.0)
    assert rel < 1e-12
    return tr, dict(**info, adjustment_J=added * RHO_CP, relative_update_error=rel)


def run(work, db_path, out, key):
    if digest(db_path) != ARCHIVE:
        raise ValueError("Wrong archive")
    case = read_case(work, key)
    ref, cache, cfg, data, grid, _w, _geo, clock = case
    origin = data["issue"]
    ix = int(np.searchsorted(clock, origin))
    assert ix % 3 == 0 and clock[ix] == origin
    sites = {s["site"]: grid.channel_ids.index(s["channel"]) for s in cfg["temp_checks"]}
    assert set(sites) == set(SITES) and not any(q["site"] in sites for q in cfg["temperature"]["water"])
    report = {
        "issue": origin,
        "end": int(clock[-1]),
        "water": cache,
        "forcing": ref["checks"]["operated_quality"]["inputs_sha256"],
        "stations": sites,
        "control_hash": ref["heat_sha256"],
        "budgets": {},
        "groups": {},
        "donors": {},
    }
    past, control, report["budgets"]["warm"] = pass_water(case, 1, ix)
    future, _, report["budgets"]["base"] = pass_water(case, ix, len(clock) - 1, snapshot(control))
    common = np.concatenate([past, future[1:]])
    if hashlib.sha256(common.astype("<f4").tobytes()).hexdigest() != ref["heat_sha256"]:
        raise ValueError("Original control does not reproduce")
    print(key, "control identical", flush=True)
    perturbed, raised, report["budgets"]["probe"] = pass_water(case, 1, ix, probe=True)
    db = sqlite3.connect(db_path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    for name, col in sites.items():
        rows = readings(db, name, origin - 25 * 3600, origin)
        report["donors"][name] = donor(rows, origin, past[:, col], perturbed[:, col])
    db.close()
    forecasts = {mode: future[1:, [sites[k] for k in SITES]].copy() for mode in ("base", "A", "B", "C")}
    for group, targets in enumerate(GROUPS):
        donors = GROUPS[1 - group]
        assert set(donors).isdisjoint(targets)
        analyses = report["groups"][str(group)] = {"targets": targets, "sources": donors, "modes": {}}
        for mode in ("A", "B", "C"):
            state, info = initialize(control, raised, [report["donors"][s] for s in donors], mode)
            analyses["modes"][mode] = info
            print(key, targets, mode, info, flush=True)
            if state is None:
                continue
            branch, _, budget = pass_water(case, ix, len(clock) - 1, state)
            for site in targets:
                forecasts[mode][:, SITES.index(site)] = branch[1:, sites[site]]
            report["budgets"][mode + str(group)] = budget
    np.savez(out / (key + ".npz"), times=clock[ix + 3 :: 3], sites=SITES, **forecasts)
    (out / (key + ".json")).write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
    print(key, "finished", flush=True)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:4]), sys.argv[4])
