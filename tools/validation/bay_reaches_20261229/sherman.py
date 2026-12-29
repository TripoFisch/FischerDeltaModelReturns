"""Reconcile the local hydraulic ledger, with signed raw flows retained."""

from pathlib import Path
import json, os
import numpy as np
import replay_tide as rt

HERE = Path(__file__).resolve().parent
SCR = Path(os.environ["SCR"])
CHANNELS = (281, 282, 283, 285, 286, 295, 296, 297, 299, 301)
INTERNAL = (459, 460, 462, 470, 471)
PORTS = {
    354: "SacEast",
    355: "SacWest",
    461: "DonlonEast",
    467: "DonlonWest",
    47: "BroadSouth",
}


def water(c):
    os.chdir(Path(os.environ["RESEARCH"]) / "hypothesis" / c)
    st, proof = rt.frozen(c)
    w, _, g, i, last = st[:5]
    rt.water_check(w, proof)
    js = np.array([g.channel_ids.index(x) for x in CHANNELS])
    net = g.net
    nodes = np.r_[
        [g.node_ids[k] for k in net.up[js]], [g.node_ids[k] for k in net.down[js]]
    ]
    assert set(nodes) == set(INTERNAL) | set(PORTS)
    for n in INTERNAL:
        k = g.node_ids.index(n)
        assert not net.is_boundary[k] and k not in g.qext_at[~g.qext_pool]
        assert all(k not in b.bank_node for b in net.basins) and k not in net.open_node
        assert np.isin(np.flatnonzero((net.up == k) | (net.down == k)), js).all()
    v = w.volume[i : last + 1, js].astype(float)
    fl = w.flow[i + 1 : last + 1, js].astype(float) * g.dt
    raw = np.column_stack((fl[:, :, 0], -fl[:, :, 1]))
    # Net inflow to each reach must be its volume change. Net inflow
    # to each interior node must vanish. Projection of rounding errors
    # to the closest compatible face volumes in ordinary Euclidean norm.
    eye = np.eye(len(js))
    rows = np.vstack([np.c_[eye, eye]] + [np.float64(nodes == n) for n in INTERNAL])
    rhs = np.column_stack([np.diff(v, axis=0), np.zeros((len(fl), len(INTERNAL)))])
    discrepancy = raw @ rows.T - rhs
    change = discrepancy @ np.linalg.pinv(rows).T
    x = raw - change
    assert abs(x @ rows.T - rhs).max() < 1e-7
    idx = [np.flatnonzero(nodes == n).item() for n in PORTS]
    ch = {n: j for j, n in enumerate(CHANNELS)}
    routes = {
        "east": raw[:, ch[281]],
        "west": raw[:, ch[286]],
        "cross": -raw[:, ch[295] + len(js)],
        "lower_east": -raw[:, ch[283] + len(js)],
        "lower_west": -raw[:, ch[299] + len(js)],
        "lower_broad": -raw[:, ch[285] + len(js)],
        "threemile": -w.flow[i + 1 : last + 1, g.channel_ids.index(310), 0].astype(
            float
        )
        * g.dt,
    }
    for n in [296, 297, 301]:
        routes[str(n)] = -raw[:, ch[n] + len(js)]
    routes["south"] = routes["lower_east"] + routes["lower_west"]
    # Ebb and flood proxies use a main channel at the instantaneous
    # local river end of the exchange. Positive = seaward in this grid.
    regimes = {
        n: w.flow[i + 1 : last + 1, g.channel_ids.index(n), 0] > 0
        for n in (435, 51, 48)
    }

    def describe(k, a):
        proxy = 435 if k in ("east", "west") else 48 if k == "threemile" else 51
        ebb = regimes[proxy]
        rate = a / g.dt
        return dict(
            net=rate.mean(),
            positive=np.maximum(rate, 0).mean(),
            negative=np.minimum(rate, 0).mean(),
            ebb=rate[ebb].mean(),
            flood=rate[~ebb].mean(),
            ebb_hours=ebb.sum() * g.dt / 3600,
            proxy=proxy,
        )

    diag = dict(
        mean_m3_s={k: describe(k, a) for k, a in routes.items()},
        hours=len(fl) * g.dt / 3600,
        storage_delta_m3=(v[-1] - v[0]).sum(),
        raw_port_m3=raw[:, idx].sum(),
        gross_m3=abs(raw[:, idx]).sum(),
        raw_residual_m3=raw[:, idx].sum() - (v[-1] - v[0]).sum(),
        raw_peak_node_m3=abs(discrepancy[:, len(js) :]).max(),
        raw_peak_reach_m3=abs(discrepancy[:, : len(js)]).max(),
        adjustment_l1_fraction=np.abs(change).sum() / np.abs(raw).sum(),
        peak_adjustment_m3_s=np.max(abs(change)) / g.dt,
        sign_changes=int(((raw * x < 0) & (abs(raw) > 1e-7)).sum()),
        min_volumes_m3=dict(zip(CHANNELS, v.min(axis=0))),
    )
    np.savez(
        SCR / (c + "-faces.npz"),
        v=v,
        x=x,
        nodes=nodes,
        idx=idx,
        n=net.n[js],
        dt=g.dt,
        raw=raw,
    )
    print(
        c,
        *(round(diag["mean_m3_s"][k]["net"], 1) for k in routes),
        *(
            f"{diag[k]:.3g}"
            for k in (
                "raw_residual_m3",
                "raw_peak_node_m3",
                "adjustment_l1_fraction",
                "peak_adjustment_m3_s",
                "sign_changes",
            )
        ),
    )
    return diag


def save(file, obj):
    (HERE / file).write_text(
        json.dumps(obj, indent=2, allow_nan=False, default=lambda x: x.item()) + "\n"
    )


if __name__ == "__main__":
    save("pumping.json", {c: water(c) for c in os.environ["CASES"].split()})
