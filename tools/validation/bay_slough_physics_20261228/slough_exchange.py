"""Attribute error to the background and within-tide variation on identical masks."""

import numpy as np
from replay_tide import CASES, CH, HOL, PRIOR, TARGET

from score_slough import PREVIOUS, RESISTANCE, get, read
from trial_water import save


def split(obs, y):
    delta = y - obs
    idx = np.isfinite(delta)
    e = delta[idx]
    if not len(e):
        return None
    total = float(e @ e)
    group = np.arange(len(delta))[idx] // 100
    freq = np.bincount(group)
    means = np.bincount(group, weights=e)[group] / freq[group]
    residual = e - means
    slow = float(means @ means)
    fast = float(residual @ residual)
    assert abs(total - slow - fast) < 1.0e-10 * max(1.0, total)
    return {
        "n": len(e),
        "bias": float(e.mean()),
        "background": slow,
        "swings": fast,
        "total": total,
    }


def exchange(q):
    pos = np.maximum(q, 0).sum(0) * 300
    neg = np.maximum(-q, 0).sum(0) * 300
    return {
        "positive": pos.tolist(),
        "negative": neg.tolist(),
        "gross": float((pos + neg).mean()),
        "net": float((pos - neg).mean()),
    }


def water(c):
    with np.load(PREVIOUS / (c + "-ports.npz")) as z:
        f = z["ports"]
        keys = z["keys"].tolist()
    result = []
    stations = read(PREVIOUS / (c + "-control.json"))["stations"]
    for ch in CH:
        _, a, b, *_ = next(r for r in stations if r[0] == ch)
        u, v = keys.index([a, ch]), keys.index([b, ch])
        result.append(
            np.column_stack((f[:, u, 2] - f[:, u, 0], f[:, v, 0] - f[:, v, 2])) / 300.0
        )
    return np.stack(result, axis=1)


def run():
    rows = {}
    for c in CASES:
        rows[c] = {}
        with np.load(PRIOR / (c + "-observed.npz")) as data:
            obs, names = data["actual"], data["names"].tolist()
        for arm in ("prior", *RESISTANCE):
            with get(c, arm) as p:
                y = p["y"]
                q = water(c) if arm == "prior" else p["ends"]
            assert q.shape == (3 * len(y), len(CH), 2)
            rows[c][arm] = {}
            for k, n in {**TARGET, 117: HOL}.items():
                j = names.index(n)
                value = split(obs[:, j], y[:, j])
                r = rows[c][arm][str(k)] = {"error": value}
                if k in CH:
                    r["water"] = exchange(q[:, CH.index(k)])
    save("exchange.json", rows)
    for k in ("310", "106", "144", "117"):
        print(k)
        for arm in ("prior", *RESISTANCE):
            r = [d[arm][k] for d in rows.values()]
            print(
                arm,
                [
                    round(sum(x["error"][v] for x in r if x["error"]) / 1e6, 2)
                    for v in ("background", "swings")
                ],
                [
                    round(np.median([x["water"][v] for x in r]) / 1e6, 2)
                    for v in ("gross", "net")
                ]
                if k != "117"
                else [],
            )


if __name__ == "__main__":
    run()
