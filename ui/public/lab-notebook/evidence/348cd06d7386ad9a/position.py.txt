"""Stress the small DWR pier correction without choosing a new station position."""

import numpy as np
from flow_truth import channels
from paired_review import compare
from replay_tide import qd, validate

from decker_io import DATES, EMM, FR, HOME, SCRATCH, read, record, save, solve_start
from evaluate import evaluate


def direct(c, coords):
    state, proof, obs, _ = solve_start(c)
    w, src, g, issue, last, tr, _, *_ = state
    k = g.channel_ids.index(495)
    length = g.net.length[k]
    count = int(g.net.n[k])
    centres = length * (np.arange(count) + 0.5) / count
    args = [(EMM, k, x) for x in coords]
    lo = float("inf")

    def audit(j, q, *_):
        nonlocal lo
        for z in (q.c, q.cp, q.cn):
            assert np.isfinite(z).all()
            lo = min(lo, z.min())

    rr, val, _, b = qd.run(
        w, src, g, issue, last, obs + args, every=3, start=tr, tally=audit
    )
    result = validate(c, state, proof, rr, val, b, lo)
    with np.load(SCRATCH / f"{c}-baseline.npz") as old:
        np.testing.assert_array_equal(old["y"], val[:, : len(obs)])
    return val[:, len(obs) :], centres, result


def main():
    meta, axis = channels()[495]
    delta = 5 * meta["end_m"] / axis.length
    pins = read(HOME / "aug19-inventory.json")["pins"]
    old, new = [pins[k]["x_m"] for k in ("old", "register")]
    coords = np.array([old, new, new - delta, new + delta])
    reference, centres, checks = direct("aug19", coords)
    brackets = np.searchsorted(centres, coords)
    assert np.unique(brackets).size == 1 and 0 < brackets[0] < len(centres)
    out = {
        "x_m": coords.tolist(),
        "centres_m": centres.tolist(),
        "map_m": axis.length,
        "august": checks,
        "cases": {},
    }
    for c in DATES:
        with np.load(FR / f"{c}-observed.npz") as f:
            index = f["names"].tolist().index(EMM)
            obs, t = f["actual"][:, index], f["t"]
        with (
            np.load(SCRATCH / f"{c}-baseline.npz") as base,
            np.load(SCRATCH / f"{c}-pier.npz") as pier,
        ):
            np.testing.assert_array_equal(t, base["t"])
            x, y = base["y"][:, index], pier["y"][:, index]
            fitted = x[:, None] + (y - x)[:, None] * (coords - old) / (new - old)
            if c == "aug19":
                out["peak_stencil_error"] = abs(fitted - reference).max()
                np.testing.assert_allclose(fitted, reference, atol=1e-8, rtol=0)
            for j, tag in [(2, "upstream"), (3, "downstream")]:
                values = base["y"].copy()
                values[:, index] = fitted[:, j]
                record(c, tag, t, values)
        row = out["cases"][c] = {}
        for b, lo in (("whole", 0), ("week2", 168)):
            keep = np.isfinite(obs) & ((t - t[0] + 900) > lo * 3600)
            assert keep.sum() >= 24
            row[b] = dict(
                **compare(y[keep], x[keep], obs[keep]),
                upstream=compare(fitted[keep, 2], x[keep], obs[keep])["gain"],
                downstream=compare(fitted[keep, 3], x[keep], obs[keep])["gain"],
            )
    robust = True
    for b in ("whole", "week2"):
        counts = {}
        for key in ("gain", "upstream", "downstream"):
            counts[key] = sum(r[b][key] > 0 for r in out["cases"].values())
        for i, key in enumerate(("low", "high", "drop")):
            counts[key] = sum(r[b]["stress"][i] > 0 for r in out["cases"].values())
        out[b] = counts
        robust &= min(counts.values()) >= 4
    out["robust"] = robust
    save("stencil.json", out)
    print(out["whole"], out["week2"], "robust", robust)
    evaluate("position")


if __name__ == "__main__":
    main()
