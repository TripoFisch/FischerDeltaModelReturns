"""Upper bounds and support for physical analogues, before issue only.

An index into channel_ids is distinct from its numeric external identifier.
The names are retained from each archived station sampler.
"""

from admittance import (
    G,
    HERE,
    SCR,
    area_at,
    history,
    np,
    package,
    readnet,
)
import pandas as pd
from collections import defaultdict


def excursions(a):
    out = []
    for sign in [-1, 1]:
        s = np.maximum(sign * a, 0.0) * 300
        acc = best = 0.0
        for v in s:
            acc = acc + v if v > 0 else 0.0
            best = max(best, acc)
        out.append(best)
    return out


def catalogue(c):
    folder = package(c) / ("20261119T1200Z-asof" if c == "nov19" else "run")
    survey, _ = readnet(folder / "output/hist_fc_mss.h5", 100, 4)
    w, src, g, i, last, tr, clock, given, held, hist, reading = history(c)[0]
    net = g.net
    assert len(hist) == 301 and np.all(np.diff(clock[i - 300 : i + 1]) == 300)
    q = w.flow[i - 299 : i + 1].astype(float)
    assert q.shape == (300, len(g.channel_ids), 2)
    op = w.opening_flow[i - 299 : i + 1].astype(float)
    storage = w.pool_volume[i - 300 : i + 1].astype(float)
    edges = defaultdict(list)
    for k, (u, d) in enumerate(zip(net.up, net.down)):
        edges[u].append((k, 0))
        edges[d].append((k, 1))
    ends = np.array([net.up, net.down]).T
    rows = []
    poolrows = []
    meters = []
    pairs = []
    wdict = {}
    with np.load(SCR / (c + "-admittance.npz")) as g0:
        for uid, A, W in zip(g0["rows"], g0["A"], g0["W"]):
            wdict[uid] = (A, W)
    ixs = np.array(g.channel_ids, dtype=object)
    assert np.all(ixs[: len(survey.channels)] == np.asarray(survey.channel_ids))
    for k, uid in enumerate(ixs):
        if uid not in wdict:
            continue
        A, W = wdict[uid]
        h = A / W
        sec = survey.channels[k][-1]
        widths = np.array(
            [np.interp(A, area_at(s, np.asarray(s[0])), s[1]) for s in sec]
        )
        np.testing.assert_allclose(W, widths.mean())
        cover = float(
            np.mean([0 <= A <= area_at(s, np.asarray(s[0])).max() for s in sec])
        )
        speed = q[:, k].mean(1) / A
        neg, pos = excursions(speed)
        branch = [len(edges[u]) for u in ends[k]]
        tag = dict(
            case=c,
            channel=uid,
            fromnode=g.node_ids[net.up[k]],
            tonode=g.node_ids[net.down[k]],
            nsec=len(sec),
            covered=cover,
            length=net.length[k],
            width=W,
            depth=h,
            m2=A,
            dx=net.dx[net.first[k]],
            variation=widths.std() / W,
            br=min(branch),
            links=max(branch),
            boundary=bool(np.any(net.is_boundary[ends[k]])),
            open_ends=np.isin(ends[k], net.open_node).sum(),
            negative=neg,
            positive=pos,
            frac=min((speed < 0).mean(), (speed > 0).mean()),
            peak=max(abs(speed)),
            mean=np.mean(speed),
            typical=np.median(abs(speed)),
            proximal=tr.c[net.first[k]],
            distal=tr.c[net.last[k]],
            salt=hist[-1, k],
            salt_range=np.ptp(hist[:, k]),
        )
        for r, n in [(0.0001, "weak"), (0.001, "middle"), (0.0215, "ocean")]:
            # Rigid-lid equal layer linear internal speed is an upper bound
            # for unequally thick layers at the supplied density difference.
            u = 0.5 * np.sqrt(G * r * h)
            tag[n + "_speed"] = u
            tag[n + "_pass"] = np.mean(abs(speed) < u)
            tag[n + "_cells"] = u * 6.2103 * 3600 / tag["dx"]
            tag[n + "_fr"] = tag["typical"] / np.sqrt(G * r * h)
        rows.append(tag)
    for p, name in enumerate(g.pool_names):
        ix = np.flatnonzero(net.open_pool == p)
        qo = op[:, ix]
        v = storage[:, p]
        qp = qo.clip(min=0).sum(axis=1)
        qm = -qo.clip(max=0).sum(axis=1)
        vp = qp.sum() * 300
        vm = qm.sum() * 300
        for j in ix:
            n = net.open_node[j]
            a = op[:, j]
            around = [tr.c[net.last[k] if s else net.first[k]] for k, s in edges[n]]
            poolrows.append(
                dict(
                    case=c,
                    pool=name,
                    id=j,
                    node=g.node_ids[n],
                    ports=len(ix),
                    connections=len(around),
                    volume=v.mean(),
                    minimum=v.min(),
                    storage=np.ptp(v),
                    added=vp,
                    released=vm,
                    returnpart=min(vp, vm) / max(1.0e-6, v.mean()),
                    residual=(v[-1] - v[0]) - (vp - vm),
                    mutual=np.minimum(qp, qm).sum() * 300,
                    inlet=(a > 0).mean(),
                    outlet=(a < 0).mean(),
                    portin=a.clip(min=0).sum() * 300,
                    portout=-a.clip(max=0).sum() * 300,
                    salt=tr.cp[p],
                    low=min(around),
                    high=max(around),
                )
            )
    for name, k, x in given + held:
        assert 0 <= x <= net.length[k] + 0.01
        L = net.length[k]
        u = ixs[k]
        for face, n in enumerate(ends[k]):
            dist = [x, L - x][face]
            area = w.volume[i - 299 : i + 1, k] / L
            assert area.min() > 0
            qleave = q[:, k, face] * (1 - 2 * face)
            exc = excursions(qleave / area)[1]
            branches = [(j, e) for j, e in edges[n] if j != k]
            driven = np.asarray([q[:, j, e] * (2 * e - 1) for j, e in branches]).T.clip(
                min=0
            )
            flowing = qleave > 0
            total = max(qleave[flowing].sum(), 1.0e-12)
            multi = np.zeros(300, dtype=bool)
            if len(branches) > 1:
                frac = driven / np.maximum(1.0e-12, driven.sum(axis=1))[:, None]
                multi = (frac > 0.05).sum(axis=1) >= 2
                for b, (j, e) in enumerate(branches):
                    for r, (j2, e2) in enumerate(branches[:b]):
                        ok = flowing & (frac[:, b] > 0.05) & (frac[:, r] > 0.05)
                        if not ok.any():
                            continue
                        gap = hist[1:, j] - hist[1:, j2]
                        pairs.append(
                            dict(
                                case=c,
                                site=name,
                                channel=u,
                                node=g.node_ids[n],
                                in1=ixs[j],
                                in2=ixs[j2],
                                steps=ok.sum(),
                                pairshare=qleave[ok].sum() / total,
                                contrast=np.median(abs(gap[ok])),
                                signed=np.median(gap[ok]),
                                positive=(gap[ok] > 0).mean(),
                                sampler_m=dist,
                                supply_m=exc,
                                linked=exc >= dist,
                                ports=int((net.open_node == n).sum()),
                            )
                        )
            meters.append(
                dict(
                    case=c,
                    site=name,
                    channel=u,
                    node=g.node_ids[n],
                    side=face,
                    held=(name, k, x) in held,
                    distance=dist,
                    excursion=exc,
                    reaches=exc >= dist,
                    toward=flowing.sum(),
                    contributors=len(branches),
                    possible=(multi & flowing).sum(),
                    salt=tr.c[net.first[k] if not face else net.last[k]],
                    volume_fraction=qleave[flowing & multi].sum() / total,
                    outlets=int((net.open_node == n).sum()),
                    external=bool(net.is_boundary[n]),
                )
            )
    return rows, poolrows, meters, pairs


if __name__ == "__main__":
    answer = [catalogue(c) for c in "aug19 sep03 oct03 oct18 nov02 nov19".split()]
    for kind, sets in zip(["shape", "storage", "points", "pairs"], zip(*answer)):
        df = pd.DataFrame([x for s in sets for x in s])
        assert not df.isna().any().any()
        print(kind, len(df))
        df.to_csv(HERE / f"analogue-{kind}.csv", index=False)
