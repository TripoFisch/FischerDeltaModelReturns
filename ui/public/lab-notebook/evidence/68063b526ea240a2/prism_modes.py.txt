"""Offline survey tide transfers, normalized only to a pre-fitted entrance gauge."""

from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
from collect_strait import LEVELS
from orbit import fit_variant, harmonic, select
from pyproj import Proj

from prism_balance import F38, Basin
from prism_mesh import OLDER, STORE, VALID, checksum, dump

SHELF = Path(os.environ["RESEARCH"]) / "build/shelf"
VARIANTS = {
    "parts": ("parts", {}),
    "unturned": ("parts", {"rotation": 0.0}),
    "reverse": ("parts", {"rotation": -F38}),
    "light": ("parts", {"speed": 0.25}),
    "heavy": ("parts", {"speed": 1.0}),
    "closed": ("parts", {"coast": "closed"}),
    "tail": ("parts", {"coast": "tail"}),
    "mapped": ("mapped", {}),
    "shortcut": ("shortcut", {}),
    "limited": ("limited", {}),
    "fine": ("fine", {}),
    "harbor": ("harbor", {}),
    "midway": ("midway", {}),
}
FACTOR = 1233.48184
REF = LEVELS[1]


def registry():
    files = ("geometry", "harbor")
    return {
        k: v
        for f in files
        for k, v in json.loads(Path(f + ".json").read_bytes()).items()
    }


def training(window):
    if window == "2020":
        src = np.load(SHELF / "inputs.npz")
        t = src["t"][: 362 * 24]
        y = src["obs"][: 362 * 24, 1]
    elif window == "2022":
        src = np.load(OLDER / "fit-inputs.npz")
        t, y = src["t"], src["obs"][:, 1]
    else:
        raise ValueError(window)
    assert (t[0] // 86400) == (
        np.datetime64(window + "-01-01") - np.datetime64("1970-01-01")
    ).astype(int)
    assert (
        len(t) == 362 * 24
        and np.all(np.diff(t) == 3600)
        and np.isfinite(y).mean() > 0.85
    )
    law = select(t)
    assert len(law["names"]) == 56
    point = registry()["parts"]["stations"][REF]
    design = harmonic(t, law, point["lat"])
    (mean, coefs), condition = fit_variant(design, np.isfinite(y), y)
    return t, law, mean, coefs, condition


def orientation(sites):
    # UTM north has positive clockwise bearing east of the central meridian.
    projection = Proj("EPSG:26910")
    gamma = np.deg2rad(
        [
            projection.get_factors(site["lon"], site["lat"]).meridian_convergence
            for site in sites
        ]
    )
    return np.cos(gamma), np.sin(gamma)


def extract(solution, probes, rotation, reference=0):
    x, y = solution.velocity[probes].T
    cs, sn = rotation
    levels = solution.level[probes]
    normal = levels[reference]
    assert np.isfinite(normal) and abs(normal) > 1e-5
    vectors = np.column_stack([x * cs + y * sn, y * cs - x * sn])
    return normal, levels / normal, vectors / normal


def tidal_budget(basin, solution, w, scale):
    # Integrate exactly over the two positive halves of two M2 periods.
    # The reported daily exchange is the sum of the absolute volumes of
    # each ebb and each flood, not the net transport through the mouth.
    q = solution.flow * scale
    u = q[basin.west].sum()
    v = q[basin.east].sum()
    period = 2 * np.pi / w
    t = np.arange(360) * period / 360
    cycle = np.exp(1j * w * t)
    sample = (u * cycle).real
    simulated = sample.mean() * period
    prism = 2 * abs(u) / w
    assert abs(simulated) < 1e-10 * prism
    # A full cycle also has zero net change of modeled storage.
    total = (solution.level * scale) @ basin.c
    storage_rate = 1j * w * total
    assert abs(storage_rate - (u - v)) < 1e-8 * max(1, abs(u))
    assert abs((storage_rate * cycle).real.mean() * period) < 1e-10 * prism
    current = abs(q) / basin.area
    return {
        "frequency_rad_s": w,
        "period_h": period / 3600,
        "open_amplitude_m": float(abs(scale)),
        "Q_gate_m3_s": float(abs(u)),
        "Q_east_m3_s": float(abs(v)),
        "storage_rate_m3_s": float(abs(storage_rate)),
        "storage_amplitude_m3": float(abs(total)),
        "integrated_net_check_m3": float(simulated),
        "prism_m3": float(prism),
        "prism_acre_ft": float(prism / FACTOR),
        "two_floods_acre_ft": float(2 * prism / FACTOR),
        "two_ebbs_two_floods_acre_ft": float(4 * prism / FACTOR),
        "face_speed_ms": dict(
            zip(
                ("p50", "p90", "p99", "max"),
                np.quantile(current, [0.5, 0.9, 0.99, 1]).tolist(),
            )
        ),
    }


def run_mode(window, name, basis, options, terrain, loc, coef, law):
    b = Basin(terrain, **options)
    stations = [loc[k] for k in VALID]
    probes = [station["patch"] for station in stations]
    cs = orientation(stations)
    h = []
    uv = []
    sf = []
    rows = {}
    for term, f, a in zip(law["names"], law["frq"], coef, strict=True):
        w = 2 * np.pi * f / 3600
        solution = b.solve(w)
        force, level, velocity = extract(solution, probes, cs)
        sf.append(force)
        h.append(level)
        uv.append(velocity)
        rows[str(term)] = {"gate_scale_m": abs(force), **solution.budget}
        if term == "M2":
            response = tidal_budget(b, solution, w, a / force)
            if window == "2022":
                np.savez_compressed(
                    STORE / f"m2-{name}.npz",
                    level=solution.level * a / force,
                    flow=solution.flow * a / force,
                    velocity=solution.velocity * a / force,
                )
    h, uv = np.stack(h), np.stack(uv)
    np.testing.assert_allclose(h[:, 0], 1.0, rtol=0, atol=1e-12)
    keys = next(iter(rows.values()))["errors"].keys()
    maximum = {k: max(v["errors"][k] for v in rows.values()) for k in keys}
    output = Path(f"{window}-{name}.npz")
    np.savez_compressed(
        output,
        stations=np.array(VALID),
        nodes=np.array(probes),
        supported=np.array([m["accepted"] for m in stations]),
        close=np.array([m["close_and_wet"] for m in stations]),
        names=law["names"].astype(str),
        frequency_cph=law["frq"],
        level=h,
        velocity=uv,
        unit_boundary_at_sf=np.array(sf),
    )
    fields = {}
    for term in ("K1", "M2", "S2", "M4"):
        i = law["names"].tolist().index(term)
        unit = h[i]
        velocity = uv[i] * coef[i]
        # Positive lag means the peak is later than the fitted SF coefficient
        # in this phase convention, wrapped to one half-cycle in either direction.
        lag = -np.angle(unit) / (2 * np.pi * law["frq"][i]) * 60
        fields[term] = {
            k: {
                "amplitude_m": float(abs(coef[i] * unit[j])),
                "ratio": float(abs(unit[j])),
                "lag_min": float(lag[j]),
                "east_ms": float(abs(velocity[j, 0])),
                "north_ms": float(abs(velocity[j, 1])),
            }
            for j, k in enumerate(VALID)
        }
    return {
        "geometry": basis,
        "options": options,
        "file": output.name,
        "sha256": checksum(output),
        "residuals": maximum,
        "m2": response,
        "fields": fields,
    }, rows


def calculate(window):
    g = registry()
    t, law, mean, coefs, condition = training(window)
    j = law["names"].tolist().index("M2")
    result = {
        "fit": {
            "n": len(t),
            "start": int(t[0]),
            "end": int(t[-1]),
            "mean": float(mean),
            "condition": float(condition),
            "M2_m": float(abs(coefs[j])),
        },
        "equations": {"rotation_rad_s": F38, "manning": 0.02, "reference_ms": 0.5},
        "variants": {},
    }
    series = {}
    for name, (basis, options) in VARIANTS.items():
        item = g[basis]
        if not item["usable"]:
            result["variants"][name] = {"withheld": "ineligible geometry"}
            continue
        path = STORE / f"{basis}.npz"
        assert checksum(path) == item["sha256"]
        terrain = dict(np.load(path))
        record, detail = run_mode(
            window, name, basis, options, terrain, item["stations"], coefs, law
        )
        series[name] = detail
        result["variants"][name] = record
        print(
            window,
            name,
            "M2",
            round(record["m2"]["prism_acre_ft"]),
            "worst relative residual",
            f"{max(record['residuals'].values()):.2e}",
            flush=True,
        )
    dump("budget-" + window, result)
    dump("balance-" + window, series)


if __name__ == "__main__":
    for season in ("2022", "2020"):
        calculate(season)
