"""Historical diagnostic of raw WCOFS model axes and NOAA wind observations."""
import argparse
import hashlib
import json
from pathlib import Path
import tomllib

import numpy as np

from fdmr_adapters import noaa_ofs
from fdmr_plugins.roms import mesh
from fdmr_runner import coast
from fdmr_runner.native import Cycle

from continue_wind import endpoints, mean_magnitude
from gfs import HOUR, digest, require
from stations import SITES, nearest, snapshot, source_name, stats, vectors

CYCLE = 1798599600
START = 1797465600
STOP = 1798675200


def rotation(x, angle):
    x = np.asarray(x, dtype=float)
    u, v = x[..., 0], x[..., 1]
    cs, sn = np.cos(angle), np.sin(angle)
    out = np.stack((cs*u-sn*v, sn*u+cs*v), axis=-1)
    np.testing.assert_allclose(np.linalg.norm(out, axis=-1), np.linalg.norm(x, axis=-1),
                               atol=1e-12, rtol=0.)
    return out


def mapping(c, grid_dir):
    cfg = tomllib.loads(Path("regions/sf-bay-delta/coast.toml").read_text(encoding="utf8"))
    require(c.reaches["coast"].entry["flow_source"] == "noaa-ofs:wcofs cycle " + coast.stamp(CYCLE),
            "wrong forecast package")
    if not grid_dir.exists():
        g = coast.prepare_grid(cfg, grid_dir, CYCLE, dict(timeout=30, retries=1))
    else:
        g = coast.cached_grid(cfg, grid_dir)
        require(g is not None, "unusable grid")
    partner = c.reaches["bay"].geometry
    m = mesh.build(g, {**partner, "join": partner["edges"]["coast"], "id": "bay"})
    ref = c.reaches["coast"].mesh
    np.testing.assert_array_equal(ref.triangles, m.tri)
    np.testing.assert_allclose(ref.xy, np.column_stack((m.x, m.y)), atol=.051, rtol=0.)
    return m, g


def raw_check(g, m, reach):
    receipt = []
    e, x = g.eta, g.xi
    subset = [(0, 0), (e[0], e[1]-1), (x[0], x[1]-1)]
    for lead in (3, 24, 72):
        url = noaa_ofs.dap_url("wcofs", CYCLE, "f", lead)
        fields, _ = noaa_ofs.fetch_dap(url, {"ocean_time": [(0, 0)], "Uwind": subset,
                                             "Vwind": subset}, timeout=15, retries=1)
        t = coast.ROMS_EPOCH+int(fields["ocean_time"][0])
        require(t == CYCLE+lead*HOUR, "wrong model valid time")
        file = reach.days["wind", coast.utc(t)[:10]]
        data = file.layout.frame(file.path.read_bytes(), list(file.layout.times).index(t))
        pair = np.stack([fields["Uwind"][0], fields["Vwind"][0]], axis=-1)
        raw_digest = digest(pair.tobytes())
        pair = pair.astype(float)
        pair[(np.abs(pair) > 1e30).any(axis=-1)] = np.nan
        published = np.column_stack([data["wind_u"][0], data["wind_v"][0]])
        control = m.at_nodes(pair.transpose(2, 0, 1)).T
        error = float(np.abs(published-control).max())
        require(error < .001, "original wind is not raw grid wind")
        earth = m.at_nodes(rotation(pair, g.angle).transpose(2, 0, 1)).T
        approximate = rotation(published, m.at_nodes(g.angle))
        receipt.append(dict(source=url, t=t, max_original_error=error,
                            max_nodal_approximation_error=float(np.abs(earth-approximate).max()),
                            paired_input_hash=raw_digest))
    return receipt


def series(reach, times):
    values = {}
    for (group, _), day in reach.days.items():
        if group != "wind":
            continue
        data = day.path.read_bytes()
        for k, t in enumerate(day.layout.times):
            if t in times:
                pair = day.layout.frame(data, k)
                values[t] = np.column_stack((pair["wind_u"][0], pair["wind_v"][0]))
    x = np.stack([values[t] for t in times]).astype(float)
    require(np.isfinite(x).all(), "missing historical field")
    return x


def periods(a, b, select, i):
    return {label: stats(a[mask], b[mask]) for label, mask in (
        ("all", select), ("first", select & (i < 168)), ("second", select & (i >= 168)))}


def evaluate(x, reference, angle):
    i = np.arange(len(x))
    got = np.isfinite(reference).all(axis=1)
    rotated = rotation(x, angle)
    choices = {"published": x, "sign": -x, "swapped": x[:, ::-1]}
    if angle:
        choices.update(earth=rotated, inverse=rotation(x, -angle))
    results = {name: periods(a, reference, got, i) for name, a in choices.items()}
    common = got & (i >= 24) & (i < len(x)-24)
    offsets = {}
    for k in (-24, -12, -6, -3, 0, 3, 6, 12, 24):
        offsets[str(k)] = {label: stats(a[i[common]+k], reference[common])
                           for label, a in [("published", x), ("earth", rotated)]}
    return dict(diagnostics=results, lag_hours=offsets)


def run(cycle, store, grid_dir, out):
    c = Cycle(cycle/"versions/ours")
    m, g = mapping(c, grid_dir)
    angles = m.at_nodes(g.angle)
    source = raw_check(g, m, c.reaches["coast"])
    times = np.arange(START, STOP, HOUR)
    fields = {k: series(c.reaches[k], times) for k in ("bay", "coast")}
    with snapshot(store) as db:
        measured = {k: vectors(db, source_name(k), k, START, STOP) for k in SITES}
    stations = {}
    for key, reach in (("bay", c.reaches["bay"]), ("coast", c.reaches["coast"])):
        control = fields[key]
        records = {}
        for site in SITES:
            index, distance = nearest(reach, site)
            ref = measured[site]
            report = dict(distance_m=distance, support=SITES[site], node=index,
                          angle_deg=float(np.degrees(angles[index])) if key == "coast" else 0.)
            if distance <= 5000:
                obs = np.array([[ref[t]["u"], ref[t]["v"]] if t in ref else [np.nan, np.nan]
                                for t in times])
                report.update(evaluate(control[:, index], obs, angles[index] if key == "coast" else 0.))
            records[site] = report
        stations[key] = records
    a, b = endpoints(c.reaches["bay"].mesh, c.reaches["coast"].mesh)
    seam = {}
    for span in ("historical", "overlap"):
        if span == "historical":
            bay, sea = fields["bay"][:, a], fields["coast"][:, b]
        else:
            t = STOP + np.arange(46)*HOUR
            bay, sea = series(c.reaches["bay"], t)[:, a], series(c.reaches["coast"], t)[:, b]
        seam[span] = {choice: mean_magnitude(rotation(sea, sign*angles[b])-bay)
                      for choice, sign in (("before", 0), ("earth", 1), ("inverse", -1))}
    with store.open("rb") as f:
        store_hash = hashlib.file_digest(f, "sha256").hexdigest()
    receipt = dict(sources=source, seam=seam, stations=stations, angles_digest=digest(g.angle.tobytes()),
                   measurement_store=store_hash, start=START, stop_exclusive=STOP)
    with out.open("x", encoding="utf8") as fp:
        json.dump(receipt, fp, sort_keys=True, indent=2, allow_nan=False)
        fp.write("\n")
    print(seam)
    for name, locations in stations.items():
        for site, row in locations.items():
            if "diagnostics" not in row:
                continue
            print(name, site, round(row["distance_m"]), {k: (v["all"]["pairs"],
                round(v["all"].get("vector_rmse", -1.), 3), round(v["all"].get("direction_bias_deg") or 0., 1))
                for k,v in row["diagnostics"].items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("cycle", "store", "grid_dir", "out"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    run(args.cycle, args.store, args.grid_dir, args.out)
