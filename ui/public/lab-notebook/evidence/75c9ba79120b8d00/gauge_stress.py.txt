"""Stress paired comparisons without editing observations or reselecting models."""

import numpy as np
from drivers import model_flows
from replay_tide import CASES, CH, PRIOR

from score_slough import PREVIOUS, RESISTANCE, get, read
from trial_water import HERE, save

ARMS = (*RESISTANCE, "direct", "connected", "travel", "remote", "near", "pulse")


def finite_fraction(control, candidate, observed):
    a = np.linalg.norm(control - observed)
    assert a > 0
    return float(np.linalg.norm(candidate - observed) / a - 1)


def interval(a, b, obs):
    most = np.argmax(np.abs((a - obs) ** 2 - (b - obs) ** 2))
    keep = np.arange(len(obs)) != most
    runs = [finite_fraction(a, b, obs * s) for s in (1, 0.97, 1.03)]
    runs.append(finite_fraction(a[keep], b[keep], obs[keep]))
    return runs


def discharge(c, a):
    _clock, flow, _ = model_flows(c)
    old = flow[310]
    with np.load(PREVIOUS / (c + "-usgs.npz")) as data, get(c, a) as f:
        t = f["t"]
        np.testing.assert_array_equal(t, data["t"])
        q = data["flow"][:, data["keys"].tolist().index(310)]
        pos = read(PREVIOUS / "public-flow.json")["310"]["fraction"]
        step = f["ends"][:, CH.index(310)] @ np.array([1 - pos, pos])
        new = np.interp(t, t[-1] - 150 + np.arange(1 - len(step), 1) * 300, step)
        assert len(t) == len(old) and np.all(np.diff(t) == 900)
        z = read(HERE / (a + "-flow.json"))[c]["310"]
        for k, v in enumerate((old, new)):
            np.testing.assert_allclose(
                np.nanmean((v - q) ** 2) ** 0.5, z[k]["error"]["rmse"], rtol=1.0e-8
            )
        seq = (q[:-2], q[1:-1], q[2:])
        valid = np.isfinite(seq).all(0)
        return [
            finite_fraction(old[1:-1][valid], new[1:-1][valid], s * r[valid])
            for r in seq
            for s in (0.9, 1.0, 1.1)
        ]


def salt(c, a):
    with (
        get(c, "prior") as prior,
        get(c, a) as trial,
        np.load(PRIOR / (c + "-observed.npz")) as o,
    ):
        rows = {}
        base, new, obs = prior["y"], trial["y"], o["actual"]
        for k in ("t",):
            np.testing.assert_array_equal(prior[k], o[k])
            np.testing.assert_array_equal(trial[k], o[k])
        for j, name in enumerate(o["names"].tolist()):
            valid = np.isfinite(obs[:, j])
            if valid.sum() >= 24:
                rows[name] = interval(base[valid, j], new[valid, j], obs[valid, j])
    return rows


def summary(data):
    arr = np.array([r for block in data.values() for r in block.values()])
    # Ignore differences below one part in a billion in direction counts.
    tol = 1.0e-9
    hi, lo = arr.max(1), arr.min(1)
    return {
        "n": len(arr),
        "robust_wins": int((hi < -tol).sum()),
        "robust_losses": int((lo > tol).sum()),
        "ambiguous": int(((hi > tol) & (lo < -tol)).sum()),
        "small": int((np.abs(arr).max(1) <= tol).sum()),
        "losses": int((arr[:, 0] > 0.05).sum()),
        "persistent": int((lo > 0.05).sum()),
    }


def run(arms):
    report = {}
    for a in arms:
        values = {c: salt(c, a) for c in CASES}
        stats = summary(values)
        d = report[a] = {"salt": values, "summary": stats}
        if a in RESISTANCE:
            q = d["discharge"] = {c: discharge(c, a) for c in CASES}
            stats.update(worst_flow=max(max(row) for row in q.values()))
        print(a, stats)
    save("uncertainty.json", report)


if __name__ == "__main__":
    run(ARMS)
