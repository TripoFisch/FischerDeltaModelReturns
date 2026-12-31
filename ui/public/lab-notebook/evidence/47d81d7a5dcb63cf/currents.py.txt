"""Prospective, volume-preserving velocity forecasts from one existing Sturgeon issue."""
from datetime import datetime
import json
from pathlib import Path
import sys

import numpy as np

from fdmr_runner.native import Reach
from fdmr_runner.exchange import Mesh
import column
from contrast import L
from exchange_modes import momentum, sample
from horizon import Supplied
from pressure import complex_vector, geometry
from seal import (CUTOFF, ISSUE, BANDS, P, PAST, ROUTES, STEP, TEST, build, check,
                  digest, query, route, seal, sensor_names, stamp, store)


INDEX = "8cec7760c6cf3bbd9e2f178d67b9daae992e93838264ae81574c835b4d342df6"
MESH = "ac83c5d972b3f091cee5de8cc04db4921162246bbe13a380866f79457cfe02de"
SENSOR = "b98d881400b7d5f823266241ac316ba01fe94dc576a115755ed8ef8caacd9bde"
PAIR = dict(s06010="martinez", s08010="pier_richmond", s09010="southern", s10010="southern")
CASES = ("friction", "last", "week", "harmonics", "individual")
CLOCK = np.arange(ISSUE-(PAST+96)*STEP, TEST[-1]+STEP, 8*STEP)


def read(path):
    return json.loads(path.read_bytes())


def model(cycle, ledger):
    check(digest(cycle/"index.json") == INDEX, "unexpected index")
    index = read(cycle/"index.json")
    check(index["version"] == "ours", "wrong forecast branch")
    origin = int(datetime.fromisoformat(index["cycle"]).timestamp())
    db = store(ledger)
    try:
        recorded, published = db.execute(
            "SELECT c.recorded,r.published FROM cycles c JOIN publication_receipts r "
            "USING(cycle,kind) WHERE cycle=? AND kind='live:ours'", (origin,)).fetchone()
    finally:
        db.close()
    check(origin <= recorded <= published <= CUTOFF, "unavailable publication")
    entry = next(r for r in index["reaches"] if r["id"] == "bay")
    reach = Reach(cycle, index, entry)
    check(reach.geometry_sha256 == MESH and entry["layers"] == 1, "unexpected mesh")
    files = {name:digest(day.path) for (family, name), day in reach.days.items()
             if family == "flow" and name >= stamp(CLOCK[0])[:10]}
    meta = dict(cycle=stamp(origin), published=stamp(published), index=INDEX,
                geometry=MESH, native_through=entry["source_native_through"],
                source=entry["flow_source"], files=files)
    return reach, meta


def currents(root, reach, flow):
    mesh = Mesh(root/"bay/sf-bay-delta/published/20261230T2100Z", "bay")
    sections = read(L/"sections.json")["sections"]
    nodes = []
    for site in PAIR:
        match = flow[site]["mesh"]
        k = match["node"]
        ll = sections[site]["1"]["station"]
        x, y = mesh.lonlat_to_xy(*ll)
        distances = np.hypot(mesh.x-x, mesh.y-y)
        check(k == distances.argmin() and abs(distances[k]-match["distance_m"]) < 1.,
              "instrument support moved")
        check(abs(reach.geometry["depth_m"][k]-match["depth_m"]) < .001,
              "node depth changed")
        for name, prev in (("lon", mesh.lon), ("lat", mesh.lat)):
            check(abs(reach.geometry[name][k]-prev[k]) < 1.e-5, "node moved")
        nodes.append(k)
    frame = np.empty((len(CLOCK), len(nodes), 3))
    for i, t in enumerate(CLOCK):
        step = reach.read(int(t))
        check(np.all(step.water().wet[nodes]), "dry instrument")
        for k, name in enumerate(("u", "v", "level")):
            frame[i, :, k] = step.fields[name][0, nodes]
    check(np.isfinite(frame).all(), "missing transport")
    return frame


def input_check(source, sensor):
    check(digest(sensor) == SENSOR, "unknown sensor lock")
    _, rebuilt = build(source)
    # Rebuild the pressure arrays only from a matching read-only observation snapshot.
    with np.load(sensor, allow_pickle=False) as frozen:
        check(set(rebuilt) == set(frozen.files), "changed sensor inventory")
        for key, field in rebuilt.items():
            check(np.array_equal(field, frozen[key]), "unsealed forecast")
    records = {}
    db = store(source)
    try:
        for site, suffix in sensor_names():
            records[site+suffix] = query(db, site, suffix, ISSUE-STEP*PAST,
                                         ISSUE-STEP, CUTOFF)[0]
    finally:
        db.close()
    gradients = {}
    locations = read(BANDS/"contrast.json")["gauges"]
    from contrast import distance
    for key in set(PAIR.values()):
        sea, land = ROUTES[key]
        length = distance(locations[sea], locations[land])
        contrast = route(records, sea, land)
        latest = np.flatnonzero(np.isfinite(contrast).all(1))[-1]
        prior = np.where(np.isfinite(contrast).all(1, keepdims=True), contrast, 0.)
        slopes = np.zeros((len(contrast)+1+len(TEST), len(CASES), 2))
        slopes[:PAST] = prior[:, None]
        slopes[PAST] = prior[latest]
        slopes[PAST+1:, 1:] = rebuilt["p_"+key]
        gradients[key] = slopes / length
    return gradients


def deliver(site, velocity, tide, flow, slopes):
    meta = flow[site]
    bands = read(L/"split.json")[site]
    sections = read(L/"sections.json")["sections"][site]
    sensor = meta["deployment"]["measured_depth"] + tide
    primary = int(meta["realtime"])-1
    comparison = read(BANDS/"pressure.json")[site]["1"]["scores"]["contrast"]
    bins = [primary] + [k-1 for k in comparison]
    y = column.sigma(meta, sensor)[:, bins]
    check(np.isfinite(y[:, 0]).all(), "invalid primary depth")
    check(np.isfinite(y).all(), "secondary bin out of water")
    loglaw = column.analytic(velocity, sensor, y, .001)
    mean = complex_vector(velocity)
    methods = {"mean":mean[:, None]+0*y, "log":complex_vector(loglaw)}
    ctx = dict(current=mean[:, None], axis=complex_vector(column.reference(meta)),
               meta=meta, tide=tide, section=sections, band=bands)
    summary = dict(route=PAIR[site], bins=[meta["bins"][k] for k in bins],
                   deployment=meta["deployment"], widths={}, mesh=meta["mesh"])
    for width in (1, 2):
        args, at, info = geometry(ctx, width)
        check(info["min_depth_m"] > 0., "dry class")
        pred, residual, speed = momentum(*args, CASES, {}, extension=Supplied(slopes))
        check(np.max(residual) < 1.e-9, "transport mismatch")
        check(np.max(abs(pred[PAST//8]-pred[PAST//8, :1])) < 1.e-12, "unequal spin-up")
        for i, label in enumerate(CASES):
            methods[f"{label}_{width}"] = sample(pred[:, i, 2*at:2*at+2], sensor, y)
        summary["widths"][width] = dict(info, residual=float(max(residual)), speed=float(max(speed)))
    summary.update(methods=list(methods), samples=len(TEST[7::8]))
    vectors = np.stack(list(methods.values()), axis=1)[PAST//8+1:]
    return vectors, summary


def calculate(root, directory, cycle, ledger):
    reach, model_info = model(cycle, ledger)
    flow = read(L/"flowpack.json")
    frame = currents(root, reach, flow)
    gradients = input_check(root/"store/fdmr.sqlite", directory/"pressure-0600.npz")
    field = dict(t=TEST[7::8])
    check(np.array_equal(field["t"], CLOCK[12+PAST//8+1:]), "wrong velocity clock")
    checks = {}
    for j, site in enumerate(PAIR):
        tide = column.anomaly(frame[:, j, 2])[12:]
        field[site], checks[site] = deliver(site, frame[12:, j, :2], tide, flow,
                                           gradients[PAIR[site]])
    files = [P/"currents.py", P/"CURRENT.md", P/"seal.py", L/"sections.json",
             L/"split.json", L/"flowpack.json", BANDS/"pressure.json",
             BANDS/"exchange_modes.py", BANDS/"pressure.py"]
    meta = dict(start=stamp(ISSUE), cutoff=stamp(CUTOFF), first=stamp(field["t"][0]),
                end=stamp(field["t"][-1]), step=8*STEP, meters=checks, model=model_info,
                sensor_digest=SENSOR, files={p.name:digest(p) for p in files})
    return meta, field


if __name__ == "__main__":
    root, directory, cycle, ledger = map(Path, sys.argv[1:5])
    info, predictions = calculate(root, directory, cycle, ledger)
    seal(directory, "currents-0600", info, predictions)
