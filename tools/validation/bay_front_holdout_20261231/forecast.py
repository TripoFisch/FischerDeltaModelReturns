"""Earlier 48-hour salt replays. The withheld observations are unavailable to this builder."""
from collections import Counter
from contextlib import closing
import gzip
from pathlib import Path
import sys
import time
import tomllib

import numpy as np

from coupled import DELTA, Joined, history, propose
from grid import HOUR, DAY, check, clock, cycle, db, digest, iso, save
from network import Network, TIDE_FREQUENCIES, basis, catalogue, harmonics, measurements, tide
from origins import record
from recovery import relative, restore
from seal import earlier

FIRST = clock("2026-12-09T00:00Z")
LAST = clock("2026-12-14T12:00Z")
SPLIT = clock("2026-12-13T00:00Z")
STARTS = range(FIRST, LAST+1, DAY//2)
LEADS = np.arange(1, 49)*HOUR
PIERS = ("exploratorium-seabird", "374811122235001")
METHODS = ("mean", "graph", "phase", "coupled", "damped", "joined", "slow")


def locate(base, reach, sensors):
    """Only interior locations on one unambiguous wet triangle qualify."""
    geom = reach.geometry
    tri = np.array(geom["triangles"])
    corners = np.column_stack((geom["lon"], geom["lat"]))[tri]
    config = tomllib.loads((base/"model/regions/sf-bay-delta/bay.toml").read_text())
    info = {}
    for k in PIERS:
        station, = (r for r in config["quality"]["stations"] if r["site"] == k)
        record_in, = (r for r in sensors if r["id"] == k)
        xy = np.array([station["lon"], station["lat"]])
        possible = ((corners.min(1) <= xy) & (xy <= corners.max(1))).all(1)
        hit = []
        for j in np.flatnonzero(possible):
            lo = corners[j]
            decomposition = np.vstack((lo.T, np.ones(3)))
            w = np.linalg.solve(decomposition, np.r_[xy, 1.])
            if w.min() <= 0:
                continue
            check(abs(w.sum()-1) < 1.e-10 and np.allclose(w@lo, xy, atol=1.e-10, rtol=0),
                  "wrong position")
            hit.append(dict(location=xy.tolist(), elements=tri[j].tolist(), weights=w.tolist(),
                            depth=float(w@np.array(geom["depth_m"])[tri[j]]),
                            shared=record_in["node"]))
        if len(hit) == 1:
            info[k] = hit[0]
    return info


def eligibility(ledger, sensors):
    """Query only dates before this experiment, never the later December station catalogue."""
    names = {s["id"] for s in sensors} | {"MSL"}
    rows = list(ledger.execute("SELECT DISTINCT p.site,p.element "+DELTA+" ORDER BY 1,2", (FIRST,)))
    count = Counter(site for site, _ in rows)
    uses = Counter(element for _, element in rows)
    return {i:s for s, i in rows if s not in names and count[s] == uses[i] == 1}


class Marine:
    transfer = Network.transfer

    def __init__(self, reach, nodes):
        self.nodes = nodes
        graph = basis.laplacian(basis.mesh(reach.geometry), 1.)
        self.matrix, self.basin, self.report = basis.reduce_graph(graph, nodes)


def pressure(base, reach, nodes, start):
    # All selected two-hour levels strictly precede the restart.
    data = earlier(base, reach, start-14*DAY, start)[:-1:2, nodes, 0]
    phase = harmonics(np.arange(-14*DAY, 0, 2*HOUR))
    beta = np.linalg.lstsq(phase, data, rcond=None)[0]
    return (beta[1:5]-1j*beta[5:]).T


def estimates(net, joined, index, level, bay, strict, slow):
    active = np.array([v is not None for v in bay])
    reach = net.transfer(index, active)
    if reach is None:
        return None
    ids, weights = reach
    check(index not in ids, "self")
    w = weights[index]
    mean, h, lo, hi = [np.array(v) for v in zip(*(bay[j] for j in ids))]
    shift = relative(level, index, ids, .001, 1.)[0]
    phase = np.exp(1j*LEADS[:, None]*TIDE_FREQUENCIES)
    direct = w@mean + np.real(phase@np.stack([np.zeros(4), w@h, w@(h*shift)]).T)
    six = propose(joined, net, index, bay+strict, level, LEADS)
    older = propose(joined, net, index, bay+slow, level, LEADS)
    if six["donors"] == older["donors"]:
        check(six == older, "identical active donors, different values")
    values = np.column_stack((np.clip(direct, lo.min(), hi.max()), six["pred"],
                              np.array(older["pred"])[:, 2]))
    check(values.shape == (48, len(METHODS)) and np.isfinite(values).all(), "invalid forecast")
    return dict(pred=values.tolist(), donors=ids.tolist(), six=six["delta"], slow=older["delta"])


def histories(start, conn, ledger, stations, n, model, records):
    bay = [None]*n
    strict, slow = [], []
    for s in stations:
        if s["check"]:
            continue
        v = measurements(conn, s, "salinity", start-14*DAY, start, HOUR, before=start)
        status, fit = tide(v)
        if fit is None:
            fit, evidence = restore(ledger, s, "salinity", start)
            if fit is not None:
                status = "issued"
                records["restored"][s["id"]] = evidence
        records["bay"][s["id"]] = status
        bay[s["index"]] = fit
    for station in model.entry:
        fit = None
        status = {"reason":"unconnected"}
        if station["connected"]:
            fit, status = history(ledger, station["site"], station["element"], start, background=True)
        records["delta"][station["site"]] = status
        if status["reason"] == "older_mean":
            check(not fit[1].any(), "older tide")
            strict.append(None)
        else:
            strict.append(fit)
        slow.append(fit)
    return bay, strict, slow


def build(base, report):
    reach, meta, _ = cycle(base)
    nodes, specs = catalogue(base, reach)
    piers = locate(base, reach, specs)
    anchors = nodes.tolist()
    for target in piers.values():
        for v in target["elements"]:
            if v not in anchors:
                anchors.append(v)
        target["anchors"] = [anchors.index(i) for i in target["elements"]]
    node = {s["index"] for s in specs if s["id"] in PIERS}
    check(len(node) == 1, "pier support changed")
    pier, = node
    network = Marine(reach, np.array(anchors))
    report.update(methods=METHODS, stations=specs, geometry=piers, nodes=anchors,
                  starts={}, sentinels=0, shared=pier, mesh=network.report)
    with closing(db(base/"mesh-history/store/fdmr.sqlite")) as conn, closing(
            db(base.parent/"scoring219/ledger/sf-bay-delta.sqlite")) as ledger:
        connected = Joined(base/"native-cycle/versions/ours", reach, np.array(anchors), meta,
                           eligibility(ledger, specs), .5)
        report["join"] = connected.report
        check(len(connected.report["cuts"]) == 22, "changed crossing support")
        for start in STARTS:
            records = report["starts"][iso(start)] = dict(bay={}, restored={}, delta={})
            level = pressure(base, reach, np.array(anchors), start)
            donor, normal, slow = histories(start, conn, ledger, specs, len(anchors), connected, records)
            records["active"] = sum(r is not None for r in donor)
            for i in range(len(nodes)):
                def trial(values):
                    return estimates(network, connected, i, level, values, normal, slow)
                item = trial(donor)
                altered = donor.copy()
                altered[i] = None
                check(trial(altered) == item, "missing target")
                altered[i] = (1.e8, np.array([1.e9j]*4), -1.e6, 1.e6)
                check(trial(altered) == item, "extreme value")
                report["sentinels"] += 1
                if item is None:
                    continue
                if i == pier:
                    held = donor.copy()
                    held[i] = None
                    local = {}
                    for k, info in piers.items():
                        profiles = []
                        for j in info["anchors"]:
                            check(held[j] is None, "another donor is at a triangle vertex")
                            value = estimates(network, connected, j, level, held, normal, slow)
                            check(value["donors"] == item["donors"], "different triangle support")
                            profiles.append(value["pred"])
                        local[k] = np.einsum("i,ijk->jk", info["weights"], profiles).tolist()
                    item["local"] = local
                yield dict(site=i, start=start, **item)


def seal(base, dest):
    out = dest/"holdout.jsonl.gz"
    receipt = {}
    with out.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as f:
        for r in build(base, receipt):
            record(f, r)
    receipt.update(sealed=iso(time.time()), digest=digest(out))
    save(dest/"forecast.json", receipt)
    print(receipt["digest"], receipt["sentinels"], receipt["geometry"])


if __name__ == "__main__":
    seal(*map(Path, sys.argv[1:3]))
