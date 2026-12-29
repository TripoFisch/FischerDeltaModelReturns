"""Passive start-volume labels. This is an advective lower-information limit."""

import json, sys
import numpy as np
import pandas as pd
from water_weights import transition, history, links, DT, SCR, HERE, save
from region_review import CASES

LABELS = dict(
    cyg=[474], snc=[476], bend=[479], west=[481, 469], east=[480], outer=[477, 478]
)


def run(c):
    st, _ = history(c)
    w, _, g, i, e, _, clock = st[:7]
    net = g.net
    assert w.dt == DT == g.dt
    pt = json.loads((HERE / (c + "-blind-map.json")).read_bytes())["points"]
    channel = net.channel_of
    tags = np.column_stack(
        [
            np.isin(channel, [g.channel_ids.index(cid) for cid in k])
            for k in LABELS.values()
        ]
    ).astype(float)
    assert tags.sum(1).max() == 1 and tags.sum(0).min() > 0
    tags = np.column_stack([tags, 1.0 - tags.sum(1)])
    names = [*LABELS, "other"]

    def site(n, x):
        j = g.channel_ids.index(n)
        return net.first[j] + min(net.n[j] - 1, int(x / net.length[j] * net.n[j]))

    pos = np.array([site(j, x) for k, j, x in pt])
    vol = lambda k: (w.volume[k].astype(float) / net.n)[net.channel_of]
    initial = vol(i) @ tags
    mass = initial.copy()
    lost = 0.0 * mass
    zero = np.zeros(len(tags))
    proof = dict(substeps=0, rounding=0.0, mass_error=0.0, min=0.0, max=0.0)
    rows = []
    pairs = links(net)
    for k in range(i, e + 1):
        if k > i:
            P = list(transition(w, g, k, pairs, proof))
            a = vol(k - 1)
            b = vol(k)
            for h, A in enumerate(P):
                z = a + (b - a) * (h + 1) / len(P)
                v = a + (b - a) * h / len(P)
                exit = v - z @ A
                assert np.max(-exit / v) < 1e-9
                lost += exit @ tags
                tags = A @ tags
                zero = A @ zero
            mass = b @ tags
            proof["mass_error"] = max(
                proof["mass_error"], float(abs((mass + lost - initial) / initial).max())
            )
            proof["min"] = min(proof["min"], float(tags.min()))
            proof["max"] = max(proof["max"], float(tags.sum(1).max()))
        if (k - i) % 3 == 0:
            for (label, j, d), idx in zip(pt, pos, strict=True):
                rows.append(
                    dict(
                        case=c,
                        station=label,
                        hours=(clock[k] - clock[i]) / 3600,
                        **dict(zip(names, tags[idx], strict=True)),
                        outside=1.0 - tags[idx].sum(),
                    )
                )
    assert np.max(abs(zero)) == 0 and proof["mass_error"] < 1e-7
    assert proof["min"] >= 0 and proof["max"] <= 1 + 1e-8
    proof.update(
        steps=int(e - i),
        origin=names,
        initial=initial.tolist(),
        final=mass.tolist(),
        exit=lost.tolist(),
        channels=LABELS,
    )
    save(c + "-mud-labels.json", proof)
    p = pd.DataFrame(rows)
    p.to_csv(SCR / (c + "-mud-labels.csv"), index=False)
    print(c, proof["mass_error"], p.iloc[-2].cyg, flush=True)


def report():
    p = pd.concat(
        [pd.read_csv(SCR / (c + "-mud-labels.csv")) for c in CASES], ignore_index=True
    )
    p["day"] = np.ceil(p.hours / 24.0).astype(int)
    q = p.groupby(["case", "day", "station"])[list(p.columns[3:-1])].mean()
    q.to_csv(HERE / "mud-daily.csv")
    top = p.groupby(["case", "station"])[list(p.columns[3:-1])].max()
    top.to_csv(HERE / "mud-high.csv")
    print(
        q.reset_index()
        .query("day in [1,3,7,14] and station.str.contains('agency')", engine="python")
        .groupby(["station", "day"])
        .mean(numeric_only=True)
        .round(3)
        .to_string()
    )


if __name__ == "__main__":
    if len(sys.argv) == 1:
        report()
    else:
        run(sys.argv[1])
