"""Insert fixed-fraction river junctions and native two-way storage in a private solver."""
import numpy as np

from fdmr_plugins.tidal_network import _blend
from passage import FT, G, ACRE
from taper import terms

OPTIONS = ("split", "tidal", "fixed", "broad")
BRANCH = (389, 390)


def insert(net, run, label, level):
    node = net.nodes
    net.node_ids.append(("prospect", label))
    run.initial[0].append(float(level))
    net.nodes += 1
    return node


def split(net, run, code):
    """Turn prior quadrature midpoints into retained endpoints exactly, then bisect."""
    i = net.channel_ids.index(code)
    u, v, length, roughness, sections = net.channels[i]
    n = len(sections) - 1
    assert n > 0 and len(net.midpoints[i]) == n
    virtual = [sec for a, m in zip(sections[:-1], net.midpoints[i], strict=True)
               for sec in (a, m)] + [sections[-1]]
    mids = [_blend(a, b, .5) for a, b in zip(virtual, virtual[1:])]
    z, q = (np.interp(.5*np.arange(2*n+1), np.arange(n+1), x).tolist()
            for x in run.initial[1][i])
    node = insert(net, run, code, z[n])
    net.channels[i] = u, node, length/2, roughness, virtual[:n+1]
    net.channels.append((node, v, length/2, roughness, virtual[n:]))
    run.initial[1][i] = z[:n+1], q[:n+1]
    run.initial[1].append((z[n:], q[n:]))
    net.midpoints[i] = mids[:n]
    net.midpoints.append(mids[n:])
    net.channel_ids.append(("lower", code))
    return node


def surface(i, mode):
    """Bottom below design openings, tidal heights and areas in SI units."""
    z = np.array([-4.6, 2.5, 6.5, 12.]) * FT
    reference = (4.3 - 2.5) / 4.
    factor = np.full(4, reference) if mode == "fixed" else np.array([0., 0., 1., 1.])
    areas = ([1061., 180.][i] + [191., 96.][i]*factor) * ACRE
    return z.tolist(), areas.tolist()


def connect(net, run, op, specs, mode):
    assert mode in OPTIONS and not net.links
    old = len(net.pools)
    initial = run.initial[2]
    assert len(initial) == old + len(specs["gates"]) + len(net.flooded)
    assert all(e < old for e, _, _ in run.params)
    assert not any(node in endpoints for code in BRANCH
                   for endpoints in [net.channels[net.channel_ids.index(code)][:2]]
                   for node in [s[0] for s in run.stage])
    g = [split(net, run, c) for c in BRANCH]
    op.sections = net.channels
    if mode == "split":
        return
    rough = np.array([net.channels[net.channel_ids.index(c)][3] for c in BRANCH])
    branch = "recovery" if mode == "broad" else "center"
    _, _, _, drag = terms({"n": rough}, np.array([0, 1]), branch, 32)
    assert (drag > 0).all()
    # The half-link resistances share the internal passage in series.
    cross = (G * drag[2]) ** -.5
    joint = insert(net, run, "internal", np.mean([run.initial[0][j] for j in g]))
    cols = sum(map(len, net.pool_columns))
    assert sorted(v for c in net.pool_columns for v in c) == list(range(cols))
    for i, node in enumerate(g):
        c = (2*G*drag[i]) ** -.5
        openings = [(node, c, c, -1, []), (joint, cross, cross, -1, [])]
        net.pools.append((surface(i, mode), openings, -1))
        net.pool_names.append(("prospect_north", "prospect_south")[i])
        net.pool_columns.append([cols+2*i, cols+2*i+1])
        initial.insert(old+i, [run.initial[0][node], 0., 0.])
    specs["gate_elements"] = [(e+2, name) for e, name in specs["gate_elements"]]
    assert all(e == old+2+j for j, (e, _) in enumerate(specs["gate_elements"]))
    assert len(initial) == len(net.pools)+len(specs["gates"])+len(net.flooded)
