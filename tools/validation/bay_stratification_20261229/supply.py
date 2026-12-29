"""Compare vertical discretizations at fixed instrument heights."""

import ctypes
import json
from pathlib import Path

import numpy as np

from column_run import conditions, load, local, score
from section import ST, save

lib = ctypes.CDLL(str(ST / "supply.so"))
run = lib.column
arr = np.ctypeslib.ndpointer(dtype=np.float64, flags="C_CONTIGUOUS")
run.argtypes = (
    [ctypes.c_int] * 6
    + [ctypes.c_double, arr, ctypes.c_double, ctypes.c_double]
    + [arr] * 6
)
run.restype = ctypes.c_int


def stack(u, g, c, H, n, supply, L, bounds):
    v = np.full((len(u), n), np.nan)
    s = v.copy()
    stats = np.zeros(9)
    rc = run(
        len(u),
        n,
        60,
        1,
        1,
        supply,
        L,
        bounds,
        H,
        H,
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
            "net_abs": stats[7],
            "range_limiter": int(stats[8]),
            "signed_energy": stats[6] / max(1.0, stats[3]),
        },
    )


def run_case(k, info):
    from profile import weights

    w = load(k)
    H = info["pressure_m"][2]
    u, g, h, c = conditions(w)
    L = float(w["length"])
    extent = np.ascontiguousarray(abs(g * L))
    west, east = w["west"], w["east"]
    history = extent.copy()
    for i in np.flatnonzero(w["keep"]):
        x = np.r_[west[max(0, i - 99) : i + 1], east[max(0, i - 99) : i + 1]]
        history[i] = np.nanmax(x) - np.nanmin(x)
    count = round(h[0] / 0.3)
    z = info["first_m"] + 0.3 * np.arange(count)
    f = np.clip(count / 2.0 - np.arange(count), 0.0, 1.0) * 2.0 / count
    solutions = {"split": local(u, g, h, c, "coupled")}
    for n in (12, 24):
        for label, supply, bounds in [
            ("open", 0, extent),
            ("bounded", 1, extent),
            ("history", 1, history),
            ("renew", 2, extent),
            ("long", 3, extent),
        ]:
            key = label + str(n)
            args = (c, H, n, supply, L, bounds)
            v, s, stats = stack(u, g, *args)
            if n == 12:
                y, q, _ = stack(-u, -g, *args)
                np.testing.assert_allclose(v, -y, atol=1e-10)
                np.testing.assert_allclose(s, q, atol=1e-6)
                _, w0, _ = stack(u, np.zeros_like(g), *args)
                assert not np.nanmax(abs(w0))
            d = (v @ weights(z, H, n).T) @ ((f - f[::-1]) * 0.5)
            if k.endswith("CM24"):
                jump = s @ (weights(4 * 0.3048, H, n) - weights(30 * 0.3048, H, n))
            else:
                jump = s[:, : n // 2].mean(1) - s[:, n // 2 :].mean(1)
            solutions[key] = (d, jump, stats)
    result = score(w, solutions)
    previous = json.loads(Path("feedback.json").read_text())["cases"][k]
    for a, b in zip(result["halves"], previous["halves"]):
        assert abs(a["rms"]["open12"] - b["rms"]["linear_12_60"]) < 1.0e-9
    return result


if __name__ == "__main__":
    records = json.loads(Path("section.json").read_text())["profiles"]
    save(
        "supply",
        {
            "cases": {
                k: run_case(k, r) for k, r in records.items() if not r.get("missing")
            }
        },
    )
