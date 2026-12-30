"""Partition wet storage by nominal width while keeping the full pressure mode."""

import json
import pickle
import sys
from pathlib import Path

import numpy as np
from cell219 import LEVELS, ROUGH, domain, solve
from circulation import DT
from fdmr_plugins.dsm2.operated_quality import clock_of
from replay import DATES, REFERENCE, digest
from response219 import assemble, compare, grade, interpolate, levels, stage_clock
from scipy.spatial import cKDTree


def pool(w, day, clocks):
    if day not in DATES:
        raise ValueError(day)
    ref = json.loads(REFERENCE.read_bytes())["inputs"][day]
    file = (w if day == "11-19" else w / day) / "network.pickle"
    if digest(file) != ref["water_sha256"]:
        raise ValueError(day)
    with file.open("rb") as src:
        g, h, _, _ = pickle.load(src)
    net = g.net
    i, j = [
        np.flatnonzero(net.open_node == g.node_ids.index(k)).item() for k in (216, 219)
    ]
    p = net.open_pool[i]
    assert net.open_pool[j] == p
    members = net.open_pool == p
    assert {g.node_ids[x] for x in net.open_node[members]} == {
        102,
        103,
        216,
        219,
        224,
        225,
        232,
    }
    t = clock_of(g, h)
    ids = np.flatnonzero(t >= ref["issue"])
    np.testing.assert_array_equal(t[ids], clocks["time"])
    raw = h.opening_flow[ids[1:]].astype(float)
    direct = np.where(g.qext_pool, g.qext_at, -1) == p
    assert not direct.any()
    qext = h.qext[ids[1:]][:, direct].astype(float).sum(axis=1)
    volume = h.pool_volume[ids, p].astype(float)
    other = members.copy()
    other[[i, j]] = False
    return volume, raw[:, [i, j]], raw[:, other].sum(axis=1), qext


def divide(work, cap, rows):
    with np.load(work / "ground.npz") as data:
        path = data["mapped_meeting_deep"]
        bank = data["mapped"]
        bed = data["bed"]
    result = {}
    for stage in LEVELS:
        wet = np.where(bank & (bed > -200.0), np.maximum(stage - bed, 0.0), 0.0)
        model = domain(wet, path, cap, 20)
        stats, head, _, _ = solve(wet, *model, ROUGH)
        expected = rows[str(stage)]
        assert stats["valid"] and stats["conductance"] == expected["conductance"]
        mask = model[0]
        within = cKDTree(path).query(np.argwhere(mask))[0] * 10.0 <= 39.7
        row = result[str(stage)] = {"valid": True}
        for key, keep in (("channel", within), ("margin", ~within)):
            row[key] = float(wet[mask][keep].sum() * 100.0)
            row[key + "_area"] = float(keep.sum() * 100.0)
            row[key + "_share"] = float(head[mask][keep].mean()) if keep.any() else 0.5
        assert abs(row["channel"] + row["margin"] - expected["volume_m3"]) < 1.0e-6
    return result


def assess(w, day, work, rows, sub):
    with np.load(work / (day + ".npz")) as d:
        archive = dict(d)
    _, u, z = levels(archive["stage"])
    _, currents = stage_clock(archive, rows)
    q = currents["inertia"][:, 0]
    main = interpolate(sub, u, "channel")
    side = interpolate(sub, u, "margin")
    total = interpolate(rows, u, "volume_m3")
    np.testing.assert_allclose(main + side, total, atol=1.0e-7, rtol=0.0)
    loc = assemble(q, main, interpolate(sub, z, "channel_share"))
    result = grade(archive["q"], loc, main, archive["volume"])
    vol = main.mean() / archive["volume"].mean()
    rate = sum(abs(np.diff(main))) / sum(abs(np.diff(archive["volume"])))
    pool_vol, ports, other, direct = pool(w, day, archive)
    exchange = assemble(
        np.zeros(len(q)), side, interpolate(sub, z, "margin_share")
    ) * np.array([1.0, -1.0])
    margin_err = np.diff(side) - DT * exchange.sum(axis=1)
    combined = np.diff(total) - DT * (loc[:, 0] - loc[:, 1] + exchange.sum(axis=1))
    remain = pool_vol - side
    residual = ports - exchange
    prior = np.diff(pool_vol) - DT * (ports.sum(axis=1) + other + direct)
    after = np.diff(remain) - DT * (residual.sum(axis=1) + other + direct)
    guard = {
        n: compare(ports[:, i], residual[:, i]) for i, n in enumerate(("216", "219"))
    }
    gap = float(max(abs(after - prior)))
    err = float(sum(abs(combined)) / (DT * abs(loc).sum()))
    assert (
        gap < 1.0e-6
        and err < 1.0e-7
        and remain.min() > 0
        and max(abs(margin_err)) < 1.0e-6
    )
    legs = bool(result["passed"] and 0.8 <= vol <= 1.2 and 0.8 <= rate <= 1.2)
    return {
        "channel": result,
        "opening_remainder": guard,
        "mean_volume_ratio": vol,
        "gross_storage_change_ratio": rate,
        "peak_margin_ratio": float(max(side / pool_vol)),
        "minimum_remaining_pool_m3": float(remain.min()),
        "margin_gross_m3": (DT * abs(exchange).sum(axis=0)).tolist(),
        "peak_direct_m3_s": float(max(abs(direct))),
        "prior_peak_volume_residual_m3": float(max(abs(prior))),
        "after_peak_volume_residual_m3": float(max(abs(after))),
        "max_budget_change_m3": gap,
        "relative_coupled_residual": err,
        "channel_gate": legs,
        "passed": bool(legs and all(x["passed"] for x in guard.values())),
    }


def run(w, work, cap):
    rows = json.loads((work / f"grid-{cap}.json").read_bytes())["mapped"]
    sections = divide(work, cap, rows)
    output = {"sections": sections, "cases": {}}
    for d in DATES:
        r = output["cases"][d] = assess(w, d, work, rows, sections)
        print(
            cap,
            d,
            r["channel_gate"],
            r["passed"],
            np.round(
                [
                    r["mean_volume_ratio"],
                    r["gross_storage_change_ratio"],
                    r["peak_margin_ratio"],
                ],
                4,
            ),
            np.round(
                [
                    [v["gross_ratio"], v["agreement"], v["rmse_m3_s"]]
                    for test in (r["channel"]["faces"], r["opening_remainder"])
                    for v in test.values()
                ],
                4,
            ).tolist(),
            round(r["prior_peak_volume_residual_m3"], 3),
            r["peak_direct_m3_s"],
            flush=True,
        )
    (work / f"joint-{cap}.json").write_text(
        json.dumps(output, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3]))
