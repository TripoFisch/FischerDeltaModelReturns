"""Transpose the start-color probes, including every unresolved supply."""

import numpy as np
import pandas as pd
from mud_labels import (
    CASES,
    DT,
    HERE,
    LABELS,
    SCR,
    history,
    json,
    links,
    save,
    sys,
    transition,
)

DAYS = (1, 3, 7, 14)


def reverse(c):
    st, _ = history(c)
    w, _, g, i, e, _, clock = st[:7]
    assert w.dt == DT and clock[e] - clock[i] == (e - i) * DT
    net = g.net
    locations = json.loads((HERE / (c + "-blind-map.json")).read_bytes())["points"][::2]

    def index(ch, x):
        j = g.channel_ids.index(ch)
        return net.first[j] + min(net.n[j] - 1, int(x / net.length[j] * net.n[j]))

    meters = [index(a, b) for k, a, b in locations]
    names = [k for k, _, _ in locations]
    n = len(net.channel_of)
    pairs = links(net)
    vectors = np.zeros((n, 2 * len(DAYS)))
    outside = np.zeros_like(vectors)
    unresolved = np.zeros((14, vectors.shape[1]))
    proof = dict(rounding=0.0, substeps=0)
    visits = np.zeros(vectors.shape[1], dtype=int)
    for k in range(e, i, -1):
        day = (k - i - 1) // 288
        if day + 1 in DAYS and (k - i) % 3 == 0:
            off = DAYS.index(day + 1) * 2
            vectors[meters, [off, off + 1]] += 1.0
            visits[off : off + 2] += 1
        for P in reversed(list(transition(w, g, k, pairs, proof))):
            lost = (1.0 - P @ np.ones(n))[:, None] * vectors
            outside += lost
            unresolved[day] += lost.sum(axis=0)
            vectors = P.T @ vectors
    assert visits.min() >= 80
    vectors /= visits
    outside /= visits
    unresolved /= visits
    support = vectors.sum(0) + outside.sum(0)
    np.testing.assert_allclose(support, 1.0, atol=1.0e-9, rtol=0)
    lookup = {}
    for cell, u in zip(net.end_cell, net.end_node, strict=True):
        lookup.setdefault(int(cell), set()).add(str(g.node_ids[u]))
    ids = np.array([str(j) for j in g.channel_ids])
    totals = np.zeros((len(ids), len(visits)))
    np.add.at(totals, net.channel_of, vectors)
    base = pd.read_csv(HERE / "mud-daily.csv")
    rows = []
    entries = []
    maximum = 0.0
    for column in range(len(visits)):
        day = DAYS[column // 2]
        station = names[column % 2]
        ref = base[
            (base.case == c) & (base.station == station) & (base.day == day)
        ].iloc[0]
        info = dict(case=c, station=station, day=day, count=int(visits[column]))
        ages = unresolved[:, column]
        remain = vectors[:, column].sum()
        mismatch = abs(remain + ref.outside - 1.0)
        for key, labels in LABELS.items():
            val = totals[[g.channel_ids.index(k) for k in labels], column].sum()
            mismatch = max(mismatch, abs(val - ref[key]))
        maximum = max(maximum, float(mismatch))

        for j in np.where(totals[:, column] > 1e-10)[0]:
            rows.append(dict(**info, channel=ids[j], weight=totals[j, column]))
        for k in np.where(outside[:, column] > 1e-10)[0]:
            entries.append(
                dict(
                    **info,
                    cell=int(k),
                    channel=ids[net.channel_of[k]],
                    node="|".join(sorted(lookup.get(k, {"unassigned"}))),
                    weight=outside[k, column],
                )
            )
        proof[station + str(day)] = dict(
            from_initial=remain, supply_by_day=ages.tolist()
        )
    assert maximum <= 1e-7
    proof["max_forward_error"] = maximum
    save(c + "-mud-origin.json", proof)
    pd.DataFrame(rows).to_csv(HERE / (c + "-mud-origin.csv"), index=False)
    pd.DataFrame(entries).to_csv(SCR / (c + "-mud-entry.csv"), index=False)
    print(c, maximum, flush=True)


def report():
    for k in ["origin", "entry"]:
        loc = SCR if k == "entry" else HERE
        full = pd.concat(
            [
                pd.read_csv(
                    loc / (c + "-mud-" + k + ".csv"),
                    dtype={"node": str, "channel": str},
                )
                for c in CASES
            ]
        )
        ix = ["station", "day"] + (["node"] if k == "entry" else ["channel"])
        a = (full.groupby(ix).weight.sum() / len(CASES)).reset_index()
        if k == "entry":
            full.groupby(["case", *ix]).weight.sum().to_csv(
                HERE / "mud-origin-node.csv"
            )
        z = a.sort_values("weight", ascending=False)
        z.to_csv(HERE / ("mud-origin-" + k + "-mean.csv"), index=False)
        for (site, d), p in z.groupby(["station", "day"]):
            print(
                site,
                d,
                " ".join(
                    f"{v[ix[-1]]}={v.weight:.3f}" for _, v in p.iloc[:4].iterrows()
                ),
            )


if __name__ == "__main__":
    if len(sys.argv) == 1:
        report()
    else:
        reverse(sys.argv[1])
