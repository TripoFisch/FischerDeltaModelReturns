"""Compare vertical discretizations at fixed instrument heights."""

import ctypes
import json
from pathlib import Path

import numpy as np

from column_run import conditions, load, local, score
from section import ST, save

lib = ctypes.CDLL(str(ST / "stack.so"))
run = lib.column
arr = np.ctypeslib.ndpointer(dtype=np.float64, flags="C_CONTIGUOUS")
run.argtypes = [ctypes.c_int] * 5 + [ctypes.c_double] + [arr] * 6
run.restype = ctypes.c_int


def stack(u, g, c, h, n, dt, closure, log):
    v = np.full((len(u), n), np.nan)
    s = v.copy()
    stats = np.zeros(4)
    rc = run(
        len(u),
        n,
        dt,
        closure,
        log,
        h,
        *[np.ascontiguousarray(q, dtype=np.float64) for q in (u, g, c)],
        v,
        s,
        stats,
    )
    assert rc == 0, rc
    return (
        v,
        s,
        {
            "mean_speed": stats[0],
            "mean_salt": stats[1],
            "limited": int(stats[2]),
            "steps": int(stats[3]),
        },
    )


def weights(z, h, n):
    # Constant continuation outside the end-cell centres.
    ids = (np.arange(n) + 0.5) * h / n
    return np.array([np.interp(z, ids, e) for e in np.eye(n)]).T


def sample(w, k, info, par):
    u, g, _, c = conditions(w)
    h = info["pressure_m"][2]
    n = par[0]
    v, s, stats = stack(u, g, c, h, *par)
    bins = round(float(w["h"]) / 0.3)
    z = info["first_m"] + 0.3 * np.arange(bins)
    assert z.max() < h
    fraction = np.clip(bins / 2.0 - np.arange(bins), 0.0, 1.0) * 2.0 / bins
    d = (v @ weights(z, h, n).T) @ ((fraction - fraction[::-1]) * 0.5)
    if k.endswith("CM24"):
        j = s @ (weights(4 * 0.3048, h, n) - weights(30 * 0.3048, h, n))
    else:
        j = s[:, : n // 2].mean(1) - s[:, n // 2 :].mean(1)
    return d, j, stats


def controls():
    t = np.arange(500)
    u = 0.6 * np.sin(t * 0.12)
    g = 0.6 + u
    c = t * 0 + 1000
    for mode in range(3):
        args = [11.0, 12, 60, mode, 1]
        v, a, _ = stack(u, g, c, *args)
        q, b, _ = stack(-u, -g, c, *args)
        np.testing.assert_allclose(v, -q, atol=1.0e-10)
        np.testing.assert_allclose(a, b, atol=1.0e-6)
        _, x, _ = stack(u, g * 0, c, *args)
        assert not x.any()
        y, z, _ = stack(u * 0, g * 0, c, *args)
        assert not y.any() and not z.any()
        v, _, _ = stack(u * 0, g, c, *args)
        assert v[1, 0] > 0 and v[1, -1] < 0
    return {"steps": len(u), "modes": 3, "zero": True, "pressure": True, "sign": True}


def main():
    output = {"controls": controls(), "cases": {}}
    data = json.loads(Path("section.json").read_text())
    for k, r in data["profiles"].items():
        if r.get("missing"):
            continue
        w = load(k)
        sol = {"sampled": local(*conditions(w), "coupled")}
        for name, scheme in [("neutral", 0), ("pp", 1), ("scalar", 2)]:
            for n, dt, log in [
                (2, 300, 0),
                (12, 300, 0),
                (12, 300, 1),
                (12, 60, 1),
                (24, 60, 1),
            ]:
                label = f"{name}_{n}_{dt}" + ("_log" if log else "")
                sol[label] = sample(w, k, r, (n, dt, scheme, log))
        output["cases"][k] = score(w, sol)
    save("profile", output)


if __name__ == "__main__":
    main()
