"""Tides on the original coarsened NOAA wet cells, before target comparisons."""

import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import shoal_modes
from prism_balance import F38, G
from prism_mesh import PROJ, VALID, checksum
from pyproj import Geod

from hydraulic_checks import native, probe
from native_grid import WORK, save
from native_wave import NativeWave


@dataclass(frozen=True)
class Setup:
    rotation: float = F38
    speed: float = 0.5
    grid: str = "active"
    coast: str = "uniform"
    closed: bool = False


SETTINGS = {
    "native": Setup(),
    "no_turn": Setup(rotation=0.0),
    "reverse": Setup(rotation=-F38),
    "sealed": Setup(closed=True),
    "weaker": Setup(speed=0.25),
    "stronger": Setup(speed=1.0),
    "coarse": Setup(grid="unrepaired"),
    "north": Setup(coast="kelvin"),
    "phase": Setup(coast="phase"),
    "south": Setup(coast="reverse"),
}
PRIOR = ("parts", "light", "heavy", "fine")


def boundary(wave, w, kind):
    c = wave.c
    x, y = PROJ.transform(c.lon[wave.fixed], c.lat[wave.fixed])
    speed = np.sqrt(G * wave.ocean_depth)
    q = (x - np.mean(x)) * F38 / speed
    lag = (y - np.mean(y)) / speed
    if kind == "uniform":
        q = q * 0
        lag = lag * 0
    elif kind == "phase":
        q = q * 0
    elif kind == "reverse":
        q = -q
        lag = -lag
    else:
        assert kind == "kelvin"
    return np.exp(q - 1j * w * lag), {
        "depth_m": float(wave.ocean_depth),
        "speed_ms": float(speed),
        "relative_extent_s": float(np.ptp(lag)),
        "peak_amplitude_ratio": float(np.exp(np.ptp(q))),
    }


def geodetic(c, stations):
    # Estimate rotation from projected velocity coordinates to true east
    # and north at each meter using geodetic bearings. Report local scale,
    # distortion, handedness and angle instead of assuming UTM orientation.
    xy = np.column_stack([c.x, c.y])
    ref = Geod(ellps="WGS84")
    transforms = []
    stats = {}
    for key in VALID:
        q = stations[key]
        origin = np.asarray(q["weights"]) @ xy[q["node_ids"]]
        radius = np.linalg.norm(xy - origin, axis=1)
        nearby = np.argsort(radius)[:24]
        az, _, meters = ref.inv(
            np.full(len(nearby), q["lon"]),
            np.full(len(nearby), q["lat"]),
            c.lon[nearby],
            c.lat[nearby],
        )
        true = np.c_[np.sin(np.deg2rad(az)), np.cos(np.deg2rad(az))] * meters[:, None]
        # Affine translation allows targets just outside the mesh.
        X = np.column_stack([xy[nearby] - origin, np.ones(len(nearby))])
        fit, _, rank, _ = np.linalg.lstsq(X, true, rcond=None)
        u, s, v = np.linalg.svd(fit[:2])
        rot = u @ v
        assert rank == 3 and np.linalg.det(rot) > 0 and max(abs(s - 1.0)) < 0.02
        transforms.append(rot)
        stats[key] = {
            "patch_radius_m": float(max(radius[nearby])),
            "scale": s.tolist(),
            "affine_rms_m": float(np.sqrt(np.mean((X @ fit - true) ** 2))),
            "east_axis_angle_deg": float(np.rad2deg(np.arctan2(rot[0, 1], rot[0, 0]))),
        }
    return np.stack(transforms), stats


def summarize(wave, report):
    supported = {}
    for code in VALID:
        site = report["sites"][code]
        nodes = np.array(site["node_ids"])[np.array(site["weights"]) > 1.0e-10]
        supported[code] = bool(
            site["accepted"] and len(nodes) > 0 and wave.live[nodes].all()
        )
    return supported


def task(key, epoch, setup):
    _, law, amplitude, _ = shoal_modes.fit(epoch)
    c, edges, report = native(setup.grid)
    model = NativeWave(
        c, edges, rotation=setup.rotation, speed=setup.speed, closed=setup.closed
    )
    support = summarize(model, report)
    if not all(support.values()):
        return {"admissible": False, "support": support, "reason": "station support"}
    rot, stats = geodetic(c, report["sites"])
    rows = {}
    stage = []
    velocities = []
    loads = []
    details = None
    for label, frequency, a in zip(law["names"], law["frq"], amplitude, strict=True):
        name = str(label)
        w = frequency * 2.0 * np.pi / 3600.0
        field, coast = boundary(model, w, setup.coast)
        wave = model.solve(w, field=field)
        measurements = [probe(wave, report["sites"][s]) for s in VALID]
        q = np.array([x for x, y in measurements])
        force = q[0]
        assert abs(force) > 1.0e-5 and VALID[0] == "9414290"
        uv = np.einsum("ij,ijk->ik", np.stack([v for x, v in measurements]), rot)
        stage.append(q / force)
        velocities.append(uv / force)
        loads.append(force)
        rows[name] = {"unit_at_sf_m": abs(force), **wave.budget}
        if name == "M2":
            ratio = a / force
            # Saturated swing only. An element whose mean depth falls below
            # the oscillation amplitude needs a wetting and drying model.
            shallow = abs(wave.eta * ratio) > c.depth
            exposed = (
                shallow[c.tri[model.index]] & model.positive[c.tri[model.index]]
            ).any(axis=1)
            details = {
                "amplitude_sf_m": abs(a),
                "field": coast,
                "estimated_west_prism_m3": 2.0 * abs(wave.reaction.sum() * ratio) / w,
                "tidal_range_exceeds_depth_area_m2": model.area[exposed].sum(),
                "total_active_area_m2": model.area.sum(),
                "sensitivity_fraction": float(
                    model.area[exposed].sum() / model.area.sum()
                ),
                "site_amplitude_m": dict(zip(VALID, abs(q * ratio), strict=True)),
                "delay_min": dict(
                    zip(VALID, -np.angle(q / force) / (w * 60), strict=True)
                ),
            }
            if epoch == "2022":
                np.savez_compressed(
                    WORK / f"velocity-{key}.npz",
                    stage=wave.eta * ratio,
                    uv=wave.nodal * ratio,
                    velocity=wave.velocity * ratio,
                    triangles=model.index,
                )
    assert details is not None
    output = Path(f"{epoch}-{key}.npz")
    np.savez_compressed(
        output,
        names=law["names"].astype(str),
        frequency_cph=law["frq"],
        stations=np.array(VALID),
        supported=np.array([support[k] for k in VALID]),
        close=np.array([report["sites"][k]["strict"] for k in VALID]),
        level=np.stack(stage),
        velocity=np.stack(velocities),
        unit_boundary_at_sf=np.array(loads),
    )
    save(f"budget-{epoch}-{key}", rows)
    worst = max(max(v["errors"].values()) for v in rows.values())
    return {
        "admissible": True,
        "setup": vars(setup),
        "support": support,
        "orientation": stats,
        "file": output.name,
        "sha256": checksum(output),
        "worst_linear_residual": worst,
        "M2": details,
    }


def confirm():
    ledger = Path("benchmark.sha256")
    for row in ledger.read_text().splitlines():
        sha, key = row.split("  ", 1)
        assert checksum(Path(key)) == sha, key
    return checksum(ledger)


def main():
    digest = confirm()
    epoch = sys.argv[1]
    assert epoch in ("2022", "2020")
    for label in sys.argv[2:] or SETTINGS:
        report = f"trial-{epoch}-{label}"
        assert not Path(report + ".json").exists()
        try:
            entry = task(label, epoch, SETTINGS[label])
        except (
            RuntimeError,
            AssertionError,
            ValueError,
            AttributeError,
            KeyError,
        ) as exc:
            entry = {
                "admissible": False,
                "reason": type(exc).__name__,
                "message": str(exc)[:280],
            }
        save(report, {"lock": digest, **entry})
        print(
            epoch,
            label,
            entry["admissible"],
            entry.get("reason"),
            entry.get("message"),
            flush=True,
        )


if __name__ == "__main__":
    main()
