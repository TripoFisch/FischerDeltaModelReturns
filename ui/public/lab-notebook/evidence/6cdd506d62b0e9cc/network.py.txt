"""Station support and transfer operators on a frozen native Bay mesh."""
import tomllib

import numpy as np
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import splu

import fdmr_geo
from fdmr_plugins.salinity import from_conductance
from fdmr_runner.baselines import harmonics, TIDE_FREQUENCIES
from tools.validation.bay_supply_graph_20261231 import supply as basis
from grid import Patch, HOUR, DAY, check
from transport import exchange
from seal import earlier


KINDS = ("salinity", "temperature")


def catalogue(base, reach):
    cfg = tomllib.loads((base/"model/regions/sf-bay-delta/bay.toml").read_text())["quality"]
    geom = reach.geometry
    locations, sensors = [], []
    for station in cfg["stations"]:
        if "salinity" not in station and "conductance" not in station:
            continue
        angle = np.cos(np.radians(station["lat"]))
        d = np.hypot((np.asarray(geom["lon"])-station["lon"])*angle,
                     np.asarray(geom["lat"])-station["lat"])*fdmr_geo.M_PER_DEG
        node = int(d.argmin())
        check(d[node] <= cfg["near_m"], "unmapped station")
        if node not in locations:
            locations.append(node)
        sensors.append(dict(id=station["site"], source=station["source"], name=station["name"],
                            check=station.get("check_only", False), node=node, distance=float(d[node]),
                            index=locations.index(node), salinity=station.get(
                                "salinity", station.get("conductance")), temperature=station["temperature"],
                            convert="salinity" not in station))
    check(len({s["index"] for s in sensors if not s["check"]}) ==
          sum(not s["check"] for s in sensors), "multiple donors at one node")
    return np.asarray(locations), sensors


def measurements(conn, sensor, kind, t0, t1, step, before=None):
    """Only actually recorded simultaneous observations. End is exclusive."""
    length = (t1-t0)//step
    columns = []
    for parameter in sensor[kind]:
        row = conn.execute("SELECT id,unit FROM series WHERE source=? AND site=? AND parameter=?",
                           (sensor["source"], sensor["id"], parameter)).fetchone()
        if row is None:
            continue
        convert = sensor["convert"] and kind == "salinity"
        expected = "uS/cm" if convert else "psu" if kind == "salinity" else "degC"
        check(row[1] == expected, "station units")
        series = np.full(length, np.nan)
        for t, value, receipt in conn.execute(
                "SELECT t,value,fetched_at FROM obs WHERE series_id=? AND value IS NOT NULL "
                "AND t>=? AND t<? AND ((t-?) % ?)=0 AND fetched_at>=t AND "
                "(? IS NULL OR fetched_at<?)", (row[0], t0, t1, t0, step, before, before)):
            check(before is None or t <= receipt < before, "late measurement")
            if np.isfinite(value):
                series[(t-t0)//step] = value
        columns.append(from_conductance(series) if convert else series)
    if not columns:
        return np.full(length, np.nan)
    readings = np.stack(columns)
    count = np.isfinite(readings).sum(0)
    return np.divide(np.nansum(readings, axis=0), count, out=np.full(length, np.nan), where=count > 0)


class Network:
    def __init__(self, reach, nodes):
        self.nodes = nodes
        graph = basis.laplacian(basis.mesh(reach.geometry), 1.)
        self.matrix, self.basin, self.report = basis.reduce_graph(graph, nodes)
        _, labels = connected_components(graph, directed=False)
        interior = np.isin(labels, self.basin)
        interior[nodes] = False
        # Extend basis functions from the 15 station nodes to the full wet mesh.
        extend = np.zeros((graph.shape[0], len(nodes)))
        extend[nodes] = np.eye(len(nodes))
        active = graph[interior][:, interior].tocsc()
        extend[interior] = splu(active).solve(-graph[interior][:, nodes].toarray())
        check(np.max(np.abs(extend[interior].sum(1)-1)) < 1.e-8 and extend.min() > -1.e-9,
              "not a harmonic basis")
        self.patches = [Patch.connected(reach.mesh, i, 5000) for i in nodes]
        self.geometry = [p.report() for p in self.patches]
        # Fit a local mean slope through connected water cells. A constant has zero slope.
        slopes = []
        for patch in self.patches:
            tri = patch.triangle
            xy = reach.mesh.xy[tri].mean(axis=1)-reach.mesh.xy[patch.node]
            weight = np.sqrt(patch.area*reach.mesh.depth_m[tri].mean(axis=1))
            x = np.column_stack([np.ones(len(xy)), xy])
            coeff, _, rank, _ = np.linalg.lstsq(x*weight[:, None],
                                               extend[tri].mean(axis=1)*weight[:, None], rcond=None)
            check(rank == 3 and np.max(np.abs(coeff[1:].sum(1))) < 1.e-10, "plane gradient")
            slopes.append(coeff[1:])
        self.slope = np.stack(slopes)

    def transfer(self, target, active):
        regional = self.basin == self.basin[target]
        known = regional & active
        known[target] = False
        if known.sum() < 2:
            return None
        free = np.flatnonzero(regional & ~known)
        use = np.flatnonzero(known)
        block = self.matrix
        result = np.zeros((len(active), len(use)))
        result[use] = np.eye(len(use))
        result[free] = np.linalg.solve(block[np.ix_(free, free)], -block[np.ix_(free, use)])
        check(np.max(np.abs(result[regional].sum(1)-1)) < 1.e-8 and result.min() > -1.e-9,
              "invalid donor weights")
        return use, result

    def physics(self, base, reach, anchor):
        flow = earlier(base, reach, anchor-14*DAY, anchor)
        # The harmonic fit excludes anchor. The 25-hour exchange record ends at anchor.
        records = flow[:-1:2, self.nodes, :]
        t = np.arange(-14*DAY, 0, 2*HOUR)
        fit = np.linalg.lstsq(harmonics(t), records.reshape(len(t), -1), rcond=None)[0]
        waves = (fit[1:5]-1j*fit[5:]).reshape(4, len(self.nodes), 3).transpose(1, 0, 2)
        displacement = waves[:, :, 1:]/(1j*TIDE_FREQUENCIES[None, :, None])
        delays = np.full(len(self.nodes), np.nan)
        for i, patch in enumerate(self.patches):
            if not self.geometry[i]["usable"]:
                continue
            depth = patch.depth+flow[-26:, :, 0]
            volumes, _ = patch.volumes(depth)
            area, q, _ = patch.sections(depth, flow[-26:, :, 1:])
            a, b, report = exchange(volumes, area, q)
            if report["correction"] is None or report["correction"] > .25:
                continue
            j = patch.gauge
            add = a[:, 2, j+1]+(b[:, 2, 0] if j else a[:, 2, 0])
            rate = np.log1p(add/volumes[:-1, j]).mean()/HOUR
            if rate > 0:
                delays[i] = 1./rate
        return waves[:, :, 0], displacement, delays


def tide(samples, background=False):
    t = np.arange(-14*DAY, 0, HOUR)
    ok = np.isfinite(samples)
    if ok.sum() < .70*len(samples):
        return "coverage", None
    news = t[ok] >= -25*HOUR
    current = news.sum() >= 12 and np.ptp(t[ok][news]) >= 16*HOUR
    late = t[ok][-1] < -6*HOUR
    if late and not (background and current and t[ok][-1] >= -12*HOUR):
        return "age", None
    design = harmonics(t[ok])
    beta = np.linalg.lstsq(design, samples[ok], rcond=None)[0]
    residual = samples[ok]-design@beta
    shift = residual[news].mean() if current else 0.
    if late:
        return "older_mean", (beta[0]+shift, np.zeros(4, complex), samples[ok].min(), samples[ok].max())
    return "ok", (beta[0]+shift, beta[1:5]-1j*beta[5:], samples[ok].min(), samples[ok].max())
