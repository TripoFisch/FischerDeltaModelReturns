"""Two independent lead-in correction fields. Every input ends by launch."""

import sys, json
import numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from scipy.optimize import least_squares
from sherman import HERE, SCR, save
from water_weights import design, operators, history
from prepare_cloud import invert
from meter_ec import digest


def grounds(st, ground, extra, used):
    w, _, g, i = st[:4]
    net = g.net
    n = len(net.channel_of)
    a = net.face_left
    b = net.face_right
    idx = net.end_cell
    vol = w.volume[i - 299 : i + 1].astype(float).mean(0)
    area = vol[net.channel_of] / net.length[net.channel_of]
    left = np.r_[a, idx]
    right = np.r_[b, n + net.end_node]
    length = np.r_[net.dx[a], net.dx[idx] / 2]
    units = area[left] / length
    adj = coo_matrix((units, (left, right)), shape=(n + net.nodes,) * 2).tocsr()
    adj = adj + adj.T
    L = diags(np.array(adj.sum(axis=1)).ravel()) - adj
    k, component = connected_components(adj, directed=False)
    fixed = np.unique(np.r_[ground, n + np.flatnonzero(net.is_boundary), extra[used]])
    ready = np.isin(component, component[extra[used]])
    active = np.flatnonzero(ready & ~np.isin(np.arange(len(ready)), fixed))
    values = np.zeros((n + net.nodes, len(used)))
    values[extra[used], np.flatnonzero(used)] = 1.0
    values[active] = spsolve(L.tocsr()[active, :][:, active], (-L @ values)[active])
    assert np.abs((L @ values)[active]).max() < 1.0e-7
    assert values.min() > -1e-9 and np.max(values.sum(1)) < 1 + 1e-9
    assert not values[ground].any()
    return np.clip(values[:n], 0, 1)


def summaries(e, model, clock):
    r = e - model
    assert len(r) == 2016
    hours = (clock - clock[-1]) / 3600
    # Last 25 hours exclude the start boundary. Last 7 days contain exactly 672 slots.
    ok = np.isfinite(r)
    last = np.flatnonzero(ok)[-1]
    assert last == 2015
    recent = (hours > -25) & ok
    assert recent.sum() >= 80
    X = np.column_stack(
        [
            np.ones(len(hours)),
            *[
                f(2 * np.pi * hours / period)
                for period in (24, 12.4206012)
                for f in (np.cos, np.sin)
            ],
        ]
    )
    beta = np.linalg.lstsq(X[ok], r[ok], rcond=None)[0]
    scale = max(1, np.median(abs(X[ok] @ beta - r[ok])))
    robust = least_squares(
        lambda b: X[ok] @ b - r[ok], beta, loss="soft_l1", f_scale=scale
    ).x
    return dict(
        mudpair=r[recent].mean(),
        mudweek=r[ok].mean(),
        mudlast=r[last],
        mudtide=robust[0],
    )


def pre(c):
    st, _ = history(c)
    w, _, g, i, _, tr, clock, given, held = st[:9]
    loc = json.loads((HERE / (c + "-mud-past.json")).read_bytes())
    labels = loc["locations"][::2]
    pts = [(k, g.channel_ids.index(j), x) for k, j, x in labels]

    def cell(j, x):
        return int(
            g.net.first[j] + min(g.net.n[j] - 1, int(x / g.net.length[j] * g.net.n[j]))
        )

    extra = np.array([cell(j, x) for k, j, x in pts])
    ground = np.array([cell(j, x) for k, j, x in [*given, *held]])
    assert len(ground) == 43 and not np.isin(extra, ground).any()
    with (
        np.load(SCR / (c + "-mud-past.npz")) as p,
        np.load(SCR / (c + "-antecedents.npz")) as a,
    ):
        v = p["sample"][:, ::2]
        t = p["t"]
        e = a["E"]
        np.testing.assert_array_equal(a["t"], t)
        np.testing.assert_array_equal(t, clock[i - 2015 : i + 1])
        assert digest(p["sample"]) == loc["sample"]
        assert (
            digest(e) == json.loads((HERE / "mud-antecedents.json").read_text())[c]["E"]
        )
    stats = [summaries(e[:, j], v[:, j], t) for j in range(2)]
    # Recompute QC after the earlier cutoff. No future samples enter the filter.
    from beldon_check import screened, array
    from marsh import sha

    early = int(t[-1]) - 21600
    source = SCR / "previous" / (c + "-pre-E.json")
    assert (
        sha(source)
        == json.loads((HERE / "mud-inputs.json").read_text())["hashes"][source.name][
            "sha256"
        ]
    )
    for j, site in enumerate(("SNC", "CYG")):
        _, series, _ = screened(
            json.loads(source.read_bytes()), early, early, 900, 7, site
        )
        first = array(series, t)
        assert np.isnan(first[t > early]).all()
        h = (t > early - 90000) & (t <= early) & np.isfinite(first)
        assert h.sum() >= 80
        stats[j]["mudearly"] = np.mean(first[h] - v[h, j])
    inputs = {}
    proof = dict(extra=extra.tolist(), samples=stats)
    for use in [[True, True], [True, False], [False, True]]:
        m = np.array(use)
        f = grounds(st, ground, extra, m)
        for name in stats[0]:
            if m.all():
                key = name
            elif name != "mudpair":
                continue
            else:
                key = "muds" if m[0] else "mudc"
            # The historical western sensors are outside the original analysis.
            # Reduce double counting in proportion to the extra signal support.
            inputs[key] = (f @ np.array([s[name] for s in stats]), f.sum(1))
    ix, j, valid, res, bound = design(st, c)
    P, note = operators(st)
    n = len(tr.c)
    obs = e[-301:]
    mask = np.isfinite(obs)
    count = mask[1:].reshape(25, 12, 2).any(1).sum(0)
    gap = np.array([np.diff(np.r_[0, np.flatnonzero(a), 300]).max() for a in mask.T])
    assert (count >= 20).all() and (gap <= 36).all()
    limit = 0.5 * np.sum(np.where(mask, obs + v[-301:], 0), 0) / mask.sum(0)
    raw = np.where(mask, obs - v[-301:], 0)
    clipped = np.clip(raw, -limit, limit)
    for key, index, m, y in [
        ("mudsolo", extra, mask, clipped),
        (
            "mudjoint",
            np.r_[ix, extra],
            np.c_[valid, mask],
            np.c_[res["point"], clipped],
        ),
    ]:
        check = {}
        assert len(np.unique(index)) == len(index)
        sol = invert(P, index, m, y, n, check)
        inputs[key] = sol["inverse"]
        proof[key] = check
    proof["grid"] = note
    proof["shapes"] = {
        k: dict(
            affected=int((w > 1e-9).sum()),
            gauge_increment=x[extra].tolist(),
            maximum=float(abs(x).max()),
            digest=digest([x, w]),
        )
        for k, (x, w) in inputs.items()
    }
    folder = SCR / "mud"
    folder.mkdir(exist_ok=True)
    np.savez_compressed(folder / (c + "-weights.npz"), **inputs)
    save(c + "-mud-predictors.json", proof)
    print(c, stats, flush=True)


if __name__ == "__main__":
    pre(sys.argv[1])
