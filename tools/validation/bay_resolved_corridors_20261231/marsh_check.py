"""Compare table-based marsh demand with coincident wall traces.

A speed normal to a numerical bank is a proxy only. It is not an
established outlet for reversible parcel exchange.
"""

import numpy as np
from acquire import ensure
from corridor_flux import BAYS, simpson
from scipy import sparse
from scipy.sparse.csgraph import dijkstra


def assignment(env, q):
    # Pair only through fully covered wet edges, by shortest paths on the
    # retained wet graph. An adjacent bank midpoint adds half its length.
    o = env.o
    grouped = {}
    for item in env.record["storage"]:
        grouped.setdefault(item["node"], []).append(item)
    nodes = np.array(sorted(grouped))
    distance = np.array([grouped[j][0]["reach_m"] for j in nodes])
    for j, item in enumerate(nodes):
        ensure(
            all(u["reach_m"] == distance[j] for u in grouped[item]), "different reach at same mouth"
        )
    keep = env.s.covered
    graph = sparse.csr_matrix(
        (o.L[keep], tuple(o.nodes[keep].T)), shape=(len(env.data.mesh.xy),) * 2
    )
    path = dijkstra(graph, directed=False, indices=nodes, limit=float(distance.max()))
    walls = np.flatnonzero(keep & q.roles.wall)
    cost = path[:, o.nodes[walls]].min(axis=-1) + 0.5 * o.L[walls]
    cost[cost > distance[:, None]] = np.inf
    support = np.isfinite(cost).any(axis=0)
    nearest = np.argmin(cost[:, support], axis=0)
    mask = walls[support]
    region = []
    for j in range(len(nodes)):
        edges = mask[nearest == j]
        if not len(edges):
            region.append(-1)
            continue
        labels = env.regions[q.roles.owner[edges]]
        region.append(labels[0] if np.all(labels == labels[0]) else -2)
    return grouped, nodes, np.asarray(region), nearest, mask


def score(x, expected):
    ensure(np.isfinite(x).all() and np.isfinite(expected).all(), "missing paired rate")
    y = x - expected
    high = (abs(x) > 0.01) & (abs(expected) > 0.01)
    return {
        "expected_rms_m3_s": float(np.sqrt(np.mean(expected**2))),
        "rate_rms_m3_s": float(np.sqrt(np.mean(x * x))),
        "difference_rms_m3_s": float(np.sqrt(np.mean(y * y))),
        "difference_mean_m3_s": float(y.mean()),
        "closer_than_zero": int(np.sum(abs(y) < abs(expected))),
        "active": int(high.sum()),
        "opposite": int(np.sum(high & (x * expected < 0))),
        "correlation": float(np.corrcoef(x, expected)[0, 1])
        if np.std(x) > 0.001 and np.std(expected) > 0.001
        else None,
    }


def storage(env, q):
    grouped, nodes, region, nearest, edges = assignment(env, q)
    count = len(nodes)
    matrix = sparse.csr_matrix((q.roles.out[edges], (nearest, edges)), shape=(count, len(env.o.L)))
    flows = {k: simpson((matrix @ v.T).T) for k, v in q.flux.items()}
    expected = []
    activities = []
    clipped = 0
    for j in nodes:
        levels = np.array([f.level[j] for f in env.cases])
        volume = np.zeros_like(levels)
        valid = np.ones(len(levels), bool)
        for r in grouped[j]:
            z = np.array(r["levels"])
            w = np.array(r["volumes"])
            ensure(
                len(z) == len(w) > 1 and np.all(np.diff(z) > 0) and np.all(np.diff(w) >= 0),
                "unknown table",
            )
            support = (levels >= z[0]) & (levels <= z[-1])
            clipped += int(np.sum(~support))
            valid &= support
            volume += np.interp(levels, z, w)
        expected.append(np.diff(volume) / 3600)
        activities.append(valid[1:] & valid[:-1])
    rates = np.stack(expected, axis=1)
    valid = np.stack(activities, axis=1)
    result = {}
    groups = {name: region == i for i, name in enumerate(BAYS, start=1)}
    groups["all"] = region != -1
    for name, take in groups.items():
        select = take[None, :] & valid
        if not np.any(select):
            continue
        result[name] = {
            "mouths": int(take.sum()),
            "supported": int(select.sum()),
            "possible": 13 * int(take.sum()),
            "gross_storage_m3": float(np.sum(abs(rates[select])) * 3600),
            "max_demand_m3_s": float(abs(rates[select]).max()),
            "rates": {k: score(v[select], rates[select]) for k, v in flows.items()},
            "clamped_sensitivity": {
                k: score(v[:, take].ravel(), rates[:, take].ravel()) for k, v in flows.items()
            },
        }
    return {
        "units": len(env.record["storage"]),
        "mouths": count,
        "unassigned": int(np.sum(region == -1)),
        "between_regions": int(np.sum(region == -2)),
        "unlabeled": int(np.sum(region == 0)),
        "assigned_faces": len(edges),
        "out_of_table_unit_frames": clipped,
        "groups": result,
    }
