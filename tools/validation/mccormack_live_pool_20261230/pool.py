"""Isolate the installed tidal pool. No release or downstream observations."""

import hashlib
import json
import tomllib
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import fdmr_py
import numpy as np
from cover import codes, load_evidence
from fdmr_plugins.dsm2 import breach, driver, operate
from fdmr_plugins.flooded.ground import region_pools
from fdmr_runner.delta import tidal_pools
from season import DATES

ROOT = Path(__file__).resolve().parents[3]
REGION = ROOT / "regions" / "sf-bay-delta"
GAUGE = ROOT / "tools/validation/flooded_ground/stage_ben.json"


def compare_curve(levels, areas, bed, area):
    h = np.unique(np.r_[bed, levels, 1.0, 1.46, 1.55, 2.0])
    h = np.unique(np.r_[h, (h[1:] + h[:-1]) / 2])
    wet_count = np.searchsorted(np.sort(bed), h, side="right")
    analytic = area * np.maximum(h[:, None] - bed[None, :], 0).sum(axis=1)
    a = np.interp(h, levels, areas)
    volume = np.r_[0, np.cumsum(np.diff(h) * (a[:-1] + a[1:]) / 2)]
    i = int(np.argmax(abs(volume - analytic)))
    return {
        "support": len(h),
        "max_area_error": float(abs(a - wet_count * area).max()),
        "max_volume_error": float(abs(volume - analytic).max()),
        "max_at_m": h[i],
        "levels": [
            [
                l,
                np.interp(l, h, a),
                np.interp(l, h, wet_count) * area,
                np.interp(l, h, volume),
                np.interp(l, h, analytic),
            ]
            for l in [1.0, 1.46, 1.55, 2.0]
        ],
    }


def inputs():
    (p,), _ = tidal_pools(region_pools(REGION), REGION)
    with TemporaryDirectory() as d:
        root = Path(d)
        main = root / "hydro.inp"
        main.write_text("GRID\nEND\n\nINITIAL_CONDITION\nEND\n\nOPERATION\nEND\n")
        breach.add_pools(root, [main.name], [p])
        cfg = driver.read(main)
        table = cfg.rows("RESERVOIR_VOL")
        levels = np.array([float(r["ELEV"]) * breach.FT for r in table])
        areas = np.array([float(r["AREA"]) * breach.ACRE for r in table])
        # Match the production reservoir reader in dsm2/driver.py.
        assert np.all(np.diff(levels) > 1e-6)
        areas = np.maximum(areas, driver.MIN_BASIN_AREA)
        gates = driver.gate_tables(cfg).gates
        return p, levels, areas, gates


def simulate(
    dt,
    levels,
    areas,
    gates,
    bed,
    area,
    ok,
    target,
    *,
    tol=1.0e-4,
    closed=None,
    diagnose=False,
):
    from envelope import grade

    raw = json.loads(GAUGE.read_bytes())
    assert raw["station"] == "BEN"
    ts, zs = np.array(raw["values"]).T
    t0 = datetime(2025, 1, 20, 8, tzinfo=UTC).timestamp()
    end = datetime(2025, 3, 16, tzinfo=UTC).timestamp()
    times = np.arange(t0 + dt, end + 1, dt)
    n = len(times)
    stage = np.interp(times, ts, zs)
    z0 = float(np.interp(t0, ts, zs))
    settings = []
    spec = []
    for j, g in enumerate(gates):
        devices = operate._device_specs(g)
        spec.append((0, j, devices, len(settings)))
        settings.append(1.0)
        for device in devices:
            settings.extend(
                device[1:] if g.node != closed else [*device[1:7], 0.0, 0.0]
            )
    params = [(0, j, [value] * n) for j, value in enumerate(settings)]
    m = len(gates)
    assert m == 3 and sum(len(g.devices) for g in gates) == 8
    pool = (
        (levels.tolist(), areas.tolist()),
        [(i, 0.0, 0.0, -1, []) for i in range(m)],
        -1,
    )
    init = ([z0] * m, [], [[z0] + [0.0] * (m + 8)])
    solver = fdmr_py.SaintVenant(
        m,
        [],
        [pool],
        [],
        [],
        init,
        dt,
        n,
        0.6,
        tol,  # operated solver default unless checking numerical sensitivity
        [(i, stage.tolist()) for i in range(m)],
        [],
        params,
        pool_gates=spec,
    )
    rows = [solver.elements()]
    parts = 0
    accepted = {}
    for _ in times:
        try:
            count = solver.step([], [])
        except ValueError as exc:
            if not diagnose or "no convergence" not in str(exc):
                raise
            i = len(rows) - 1
            return {
                "failure": str(exc),
                "when": datetime.fromtimestamp(times[i], UTC).isoformat(),
                "neighbors": stage[max(0, i - 1) : i + 2].tolist(),
                "prior_level": rows[-1][0],
                "prior_flows": rows[-1][1 : 1 + m],
                "prior_volume": rows[-1][-1],
            }
        parts += count - 1
        if count > 1:
            # A split step may contain unequal intervals and multiple reversals.
            prev = sum(rows[-1][1 : 1 + m])
            total = duration = 0.0
            for seconds, _, el in solver.flow_parts():
                now = sum(el[1 : 1 + m])
                total += seconds * (0.6 * now + 0.4 * prev)
                duration += seconds
                prev = now
            assert abs(duration - dt) < 1e-6
            accepted[len(rows) - 1] = total
        rows.append(solver.elements())
    h = np.asarray(rows)
    q = h[:, 1 : 1 + m].sum(axis=1)
    delta = np.diff(h[:, -1]) - dt * (0.6 * q[1:] + 0.4 * q[:-1])
    for i, total in accepted.items():
        delta[i] = h[i + 1, -1] - h[i, -1] - total
    sample = datetime.fromisoformat(DATES["2025-02"]["time"]).timestamp()
    level = np.interp(sample, times, h[1:, 0])
    volume = np.interp(sample, times, h[1:, -1])
    lo, hi = bed.min(), 5.0
    for _ in range(60):
        mid = (lo + hi) * 0.5
        if area * np.maximum(mid - bed, 0).sum() < volume:
            lo = mid
        else:
            hi = mid
    return {
        "dt": dt,
        "substeps": parts,
        "start": z0,
        "level_m": level,
        "volume": volume,
        "mean_volume": h[1:, -1].mean(),
        "peak": h[1:, -1].max(),
        "peak_s": float(times[np.argmax(h[1:, -1])]),
        "max_opening_m3s": np.abs(h[:, 1 : 1 + m]).max(axis=0).tolist(),
        "net_m3": float(delta.sum()),
        "abs_m3": float(abs(delta).sum()),
        "worst_cumulative_m3": float(abs(delta.cumsum()).max()),
        "max_step_m3": float(abs(delta).max()),
        "at_level": grade(bed <= level, ok, target),
        "at_volume": grade(bed <= hi, ok, target),
        "same_volume_m": hi,
    }


def run():
    from envelope import grade
    from season import BASE, BAY

    p, levels, areas, gates = inputs()
    _, bed, area, owner, z, fixed, _ = load_evidence()
    good, c = codes(owner, z[:, :, 4])
    target = c[0] == 6
    marker = tomllib.loads((REGION / "dsm2.toml").read_text())["pool_water"][p.name][
        "below_m"
    ]
    files = [
        BASE / (BAY + ".wkb"),
        GAUGE,
        region_pools(REGION),
        REGION / "ground" / (p.name + ".json"),
        REGION / "dsm2.toml",
    ]
    return {
        "hashes": {f.name: hashlib.sha256(f.read_bytes()).hexdigest() for f in files},
        "source_nodes": [g.node for g in gates],
        "curve": compare_curve(levels, areas, bed, area),
        "contour_m": marker,
        "mapped": grade(bed <= marker, good[0], target),
        "fixed": grade(fixed, good[0], target),
        "runs": [
            simulate(dt, levels, areas, gates, bed, area, good[0], target)
            for dt in [300, 150]
        ],
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=1, allow_nan=False))
