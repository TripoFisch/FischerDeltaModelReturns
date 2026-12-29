"""Compare vertical discretizations at fixed instrument heights."""

import ctypes
import json
from pathlib import Path

import numpy as np

from column_run import conditions, load, local, score
from section import ST, save

lib = ctypes.CDLL(str(ST / "feedback.so"))
run = lib.column
arr = np.ctypeslib.ndpointer(dtype=np.float64, flags="C_CONTIGUOUS")
run.argtypes = [ctypes.c_int] * 6 + [ctypes.c_double] * 2 + [arr] * 6
run.restype = ctypes.c_int


def stack(u, g, c, h, n, dt, method, depth):
    v = np.full((len(u), n), np.nan)
    s = v.copy()
    stats = np.zeros(7)
    rc = run(
        len(u),
        n,
        dt,
        1,
        1,
        method,
        depth,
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
            "max_half_residual": stats[4],
            "mean_abs_energy": stats[5] / max(1.0, stats[3]),
            "signed_energy": stats[6] / max(1.0, stats[3]),
        },
    )


def run_case(k, r):
    from profile import sample, weights

    w = load(k)
    u, g, h, c = conditions(w)
    H = r["pressure_m"][2]
    solutions = {"split": local(u, g, h, c, "coupled")}
    bins = round(float(w["h"]) / 0.3)
    z = r["first_m"] + 0.3 * np.arange(bins)
    f = np.clip(bins / 2.0 - np.arange(bins), 0.0, 1.0) * 2.0 / bins
    from overturn import limited

    _, j, stats = sample(w, k, r, (12, 60, 1, 1))
    import profile as p

    _, x, _ = p.stack(u, g, c, H, 12, 60, 1, 1)
    jump = x[:, :6].mean(1) - x[:, 6:].mean(1)
    shift = np.r_[0.0, np.nan_to_num(jump[:-1])]
    solutions["oneway"] = (limited(w["clock"], u, g, H, shift, 1), j, stats)
    for method, name, depth in [
        (0, "neutral", H),
        (1, "linear", H),
        (2, "step", H),
        (1, "range", float(w["h"])),
    ]:
        for n, dt in [(12, 60), (12, 300), (24, 60)]:
            if method == 0 and (n, dt) != (12, 60):
                continue
            key = f"{name}_{n}_{dt}"
            v, s, diag = stack(u, g, c, H, n, dt, method, depth)
            d = (v @ weights(z, H, n).T) @ ((f - f[::-1]) * 0.5)
            full = v[:, : n // 2].mean(1)
            if k.endswith("CM24"):
                salt = s @ (weights(4 * 0.3048, H, n) - weights(30 * 0.3048, H, n))
            else:
                salt = s[:, : n // 2].mean(1) - s[:, n // 2 :].mean(1)
            solutions[key] = (d, salt, diag)
            if n == 12 and dt == 60:
                solutions[key + "_full"] = (full, salt, diag)
    return score(w, solutions)


def controls():
    t = np.arange(250)
    u = np.sin(t * 0.11)
    c = 500.0 + t * 0
    g = (u + 1) * 0.6
    for method in range(3):
        a = (11.0, 12, 60, method, 11.0)
        v, x, _ = stack(u, g, c, *a)
        q, y, _ = stack(-u, -g, c, *a)
        np.testing.assert_allclose(v, -q, atol=1.0e-10)
        np.testing.assert_allclose(x, y, atol=1.0e-6)
        _, z, _ = stack(u, g * 0, c, *a)
        assert not z.any()
        q, y, _ = stack(u * 0, g * 0, c, *a)
        assert not y.any() and not q.any()
    return True


if __name__ == "__main__":
    info = json.loads(Path("section.json").read_text())["profiles"]
    report = {"controls": controls(), "cases": {}}
    for k, r in info.items():
        if not r.get("missing"):
            report["cases"][k] = run_case(k, r)
    save("feedback", report)
