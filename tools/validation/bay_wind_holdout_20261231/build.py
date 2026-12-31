"""Build two 14-day weather-only continuation tests with the repaired control."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import numpy as np
from scipy.spatial import cKDTree

from fdmr_plugins.roms import fields
from fdmr_runner import coast
from fdmr_runner.native import Cycle

from capture import BASE, mapping
from observe import BUOYS, check_archive, digest, require, save

sys.path.insert(0, str(BASE))
from continue_wind import endpoints, export_tail, mean_magnitude
from gfs import HOUR, ORIGIN, STEP
from stations import SITES, nearest
from weather import WindGrid, original, tails

ARMS = ("control", "direct", "connected")
LABELS = ("bay", "coast")
TIMES = ORIGIN + HOUR*np.arange(337)
TAPER_M = 4000.


def read(path):
    return json.loads(path.read_bytes())


def restore(c, grid, source):
    """Rebuild only the repaired direct wind. Hold ocean fields fixed."""
    m, g = mapping(c, grid)
    info = read(source/"native-wind.json")
    require(info["saved_at"] < ORIGIN and info["code"] ==
            digest(Path(__file__).with_name("capture.py").read_bytes()), "wrong source")
    raw, fixed = {}, {}
    for report in info["records"]:
        file = source/report["file"]
        require(digest(file.read_bytes()) == report["sha256"], "changed WCOFS input")
        require(report["acquired"] <= info["saved_at"], "impossible acquisition time")
        t = report["t"]
        raw[t] = coast.mesh_box({"ofs": "raw"}, g, m, file)
        fixed[t] = coast.mesh_box({"ofs": "wcofs"}, g, m, file)
    t = np.array(sorted(raw))
    np.testing.assert_array_equal(t, TIMES[:46:3])

    def array(frames):
        hourly = fields.between(t, frames, TIMES[:46])
        return np.stack([np.column_stack((hourly[s]["wind_u"], hourly[s]["wind_v"]))
                         for s in TIMES[:46]]).astype(float)
    control = array(fixed)
    supplied, old, held = original(c.reaches["coast"], TIMES)
    require(supplied == 45 and held is not None, "coastal support changed")
    worst = float(np.linalg.norm(array(raw)-old, axis=2).max())
    require(worst < .001, "archived interpolation mismatch")
    supplied, bay, held = original(c.reaches["bay"], TIMES)
    require(supplied == 39 and held is None, "Bay support changed")
    return {"coast": control, "bay": bay}, worst


def adjust(target, distance, ids, boundary):
    """Transition the local residual to the shared edge in a single coastal cell."""
    alpha = .5*(1.+np.cos(np.pi*np.clip(distance/TAPER_M, 0., 1.)))
    return target + alpha[:, None]*(boundary[ids]-target)


def create(c, native, forecast, a, b):
    """Keep all available source wind, including the six hours of mixed supply."""
    result = {}
    for k in LABELS:
        n = len(native[k])
        choice = tails(n-1, native[k], forecast[k])
        result[k] = dict(direct=choice["direct"], connected=choice["bridge"],
                         control=(np.broadcast_to(native[k][-1], choice["direct"].shape)
                                  if k == "coast" else None))
    edge_xy = c.reaches["coast"].mesh.xy[b]
    np.testing.assert_array_equal(c.reaches["bay"].mesh.xy[a], edge_xy)
    last = len(native["coast"])-1
    diff = native["coast"][-1, b]-forecast["coast"][last, b]
    for k in LABELS:
        distance, ids = cKDTree(edge_xy).query(c.reaches[k].mesh.xy)
        local = result[k]["connected"]
        for i, row in enumerate(local):
            t = len(native[k])+i
            if t <= last:
                boundary = native["coast"][t, b]
            else:
                boundary = forecast["coast"][t, b]+np.exp(-(t-last)/STEP)*diff
            local[i] = adjust(row, distance, ids, boundary)
    return result


def directions(a, b):
    """Signed counter-clockwise vector rotation and absolute bearing distance."""
    speeds = [np.linalg.norm(x, axis=-1) for x in (a, b)]
    mask = (speeds[0]>1.) & (speeds[1]>1.)
    delta = (np.arctan2(a[..., 1], a[..., 0])-np.arctan2(b[..., 1], b[..., 0]))[mask]
    signed = np.angle(np.exp(1j*delta))
    return dict(vectors=int(mask.size), moving=int(mask.sum()),
                vector_rmse_m_s=mean_magnitude(a-b),
                max_vector_m_s=float(np.max(np.linalg.norm(a-b, axis=-1))),
                mean_abs_deg=float(np.degrees(np.mean(abs(signed)))) if len(signed) else None,
                counterclockwise_deg=float(np.degrees(np.angle(np.exp(1j*signed).mean())))
                if len(signed) else None)


def physical_files(out, k, native, variants):
    source, error, _ = export_tail(out/k/"supplied", k, TIMES[:len(native)], native)
    branches, diagnostics = {}, {}
    for arm, values in variants.items():
        if values is None:
            branches[arm] = source
            diagnostics[arm] = dict(tail_hours=0, explicit_wind_missing=len(TIMES)-len(native))
            continue
        decoded, diff, _ = export_tail(out/k/arm, k, TIMES[len(native):], values)
        branches[arm] = np.concatenate((source, decoded))
        np.testing.assert_array_equal(branches[arm][:len(native)], source)
        diagnostics[arm] = dict(tail_hours=len(decoded), roundtrip_m_s=diff,
                                first_hour_rms_change_m_s=mean_magnitude(decoded[0]-source[-1]))
    return branches, dict(supplied_hours_after_anchor=len(native)-1, supplied_error_m_s=error,
                          nodes=len(native[0]), branches=diagnostics)


def lock_sites(c, initialized, exact, forecast):
    stamp, stations = check_archive(initialized)
    require(stamp["saved_at"] < ORIGIN, "late persistence")
    points = {}
    for site in BUOYS:
        node, separation = nearest(c.reaches["coast"], site)
        require(separation <= 5000., "wind location unsupported")
        records = stations[site]
        t = max(t for t, row in records.items() if t < ORIGIN and len(row) == 3)
        require(ORIGIN-t < 6*HOUR, "stale measurement")
        arms = {k: exact["coast"][k][:, node].tolist() for k in ARMS}
        arms["source_gfs"] = forecast["coast"][:, node].tolist()
        points[site] = dict(station=SITES[site], node=node, offset_m=separation,
                            persistence=records[t], measured=t, forecast=arms)
    return dict(points=points, anchor=ORIGIN, hours=TIMES.tolist(), last_native=int(TIMES[45]),
                persisted_at=stamp["saved_at"], prior=digest((initialized/"observed.json").read_bytes()))


def build(cycle, grid, source, archive, initial, out):
    c = Cycle(cycle/"versions/ours")
    require(c.index["now"] == "2026-12-31T01:15Z", "wrong issue")
    archive_data = WindGrid(archive, first=ORIGIN)
    require(digest((archive/"wind.json").read_bytes()) ==
            "a0dcd83adc48f2ec878019e80411da9dde4c7a257b4c71ad412b391853e7ddaa", "unrecognized GFS")
    native, residual = restore(c, grid, source)
    forecast = {k: archive_data.points(c.reaches[k].geometry["lon"], c.reaches[k].geometry["lat"],
                                       TIMES) for k in LABELS}
    a, b = endpoints(*(c.reaches[k].mesh for k in LABELS))
    require(len(a) == len(b) == 67, "join changed")
    candidates = create(c, native, forecast, a, b)
    out.mkdir(mode=0o700, exist_ok=False)
    exact, summary, seam = {}, {}, {}
    for k in LABELS:
        exact[k], summary[k] = physical_files(out, k, native[k], candidates[k])
    for arm in ARMS:
        bay, sea = exact["bay"][arm][:, a], exact["coast"][arm][:, b]
        seam[arm] = dict(supplied=directions(bay[:40], sea[:40]))
        if arm != "control":
            seam[arm].update(mixed=directions(bay[40:46], sea[40:46]),
                             extended=directions(bay[46:], sea[46:]))
            if arm == "connected":
                require(all(seam[arm][k]["max_vector_m_s"] <= .001 for k in ("mixed", "extended")),
                        "discontinuous weather trial")
        else:
            require(len(bay) == 40, "unknown wind cannot be scored")
    save(out/"station-forecast.json", lock_sites(c, initial, exact, forecast))
    record = dict(arms=summary, join=seam, last_data=read(source/"native-wind.json")["saved_at"],
                  coast_original_max_m_s=residual, horizon=336,
                  coordinates={k: c.reaches[k].geometry_sha256 for k in LABELS},
                  end=datetime.fromtimestamp(TIMES[-1], timezone.utc).isoformat())
    save(out/"field-results.json", record)
    print("Encoded", len(list(out.rglob("*.fdf"))), "files")
    print(json.dumps(seam, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for arg in ("cycle", "grid", "source", "archive", "initial", "out"):
        ap.add_argument(arg, type=Path)
    a = ap.parse_args()
    build(a.cycle, a.grid, a.source, a.archive, a.initial, a.out)
