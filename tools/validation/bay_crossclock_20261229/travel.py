"""First-element tracking. Sweep both orientations with independently halved steps."""

from ctypes import CDLL, POINTER, c_double, c_int
from itertools import product

import numpy as np

from crossing_input import SCENARIOS, ST, digest, lock, read, save

METHODS = ("velocity", "transport", "macro")
SOURCES = ("axis", "reference", "certificate", "midpoint")
TIMES = (1.0, 7.5, 30.0, 300.0)
LIB = CDLL(str(ST / "solver.so"))
F = POINTER(c_double)
LIB.travel.argtypes = [F, F, F, c_int, c_int, c_int, c_double, F]
LIB.travel.restype = c_int


def run(cell, rows, seconds, method, source, dt):
    n = len(seconds)
    assert cell.shape == (50,) and rows.shape == (n, 44) and seconds.shape == (n,)
    assert (
        np.isfinite(cell).all()
        and np.isfinite(rows).all()
        and (np.diff(seconds) >= 300.0).all()
    )
    assert cell[47] in (0.0, 1.0, 2.0) and cell[48] in (0.0, 1.0, 2.0)
    field = [np.ascontiguousarray(q, dtype=np.float64) for q in (cell, rows, seconds)]
    out = np.full((n, 20), np.nan)
    code = LIB.travel(
        *(q.ctypes.data_as(F) for q in field),
        n,
        METHODS.index(method),
        SOURCES.index(source),
        dt,
        out.ctypes.data_as(F),
    )
    assert code == 0
    return out


def validation():
    # A 100 m right triangle, y=0 aperture and vertical current in m/s.
    cell = np.zeros(50)
    cell[:6] = [-0.01, -0.01, 0.01, 0.0, 0.0, 0.01]
    cell[42:] = [0.0, -1.0, 0.6, 0.4, 0.0, 0.0, 0.0, 100.0]
    rows = np.zeros((3, 44))
    rows[:, :3] = 2.0
    rows[:, 40] = 2.0
    rows[:, 42:44] = 0.001
    seconds = np.array([0.0, 900.0, 1800.0])
    errors = []
    for method in METHODS:
        for u in (0.05, -0.05):
            # Both directions begin at index 1, with the same speed decay.
            speed = np.array([0.5 * u, u, 0.5 * u])
            rows[:, [4, 6, 8]] = speed[:, None]
            rows[:, 39] = -speed
            rows[:, 41] = -speed * 200.0
            calc = run(cell, rows, seconds, method, "axis", 0.5)[1]
            assert calc[3] == 0.0 and calc[0] == np.sign(u)
            truth = np.array([abs(u) * (t - 0.25 * t * t / 900.0) for t in TIMES])
            errors.append(float(abs(calc[8:18:3] * 100.0 - truth).max()))
        # Uniformly reversing flow. The exact crossing is twice the slack time.
        speed = np.array([0.0, 0.05, -0.45])
        rows[:, [4, 6, 8]] = speed[:, None]
        rows[:, 39] = -speed
        rows[:, 41] = -speed * 200.0
        q = run(cell, rows, seconds, method, "axis", 0.25)[1]
        assert q[3] == 1 and abs(q[1] - 90.0) < 1.0e-8 and abs(q[4] - 180.0) < 1.0e-8
    assert max(errors) < 1.0e-9
    return {
        "constant_depth_tests": len(errors),
        "max_error_m": max(errors),
        "reversals": 3,
        "slack_s": 90.0,
        "return_s": 180.0,
    }


def prepare(payload, k):
    def item(name):
        return payload[f"j{k}_" + name]

    a, b = item("e")
    low = a if item("neighbour")[a] < item("neighbour")[b] else b
    alt = 1.0 / np.linalg.norm(item("grad")[3 - a - b])
    meta = np.concatenate(
        [np.ravel(item(k)) for k in ("grad", "local", "cubic", "normal", "axis", "j")]
        + [np.array([low, alt])]
    )
    n = len(payload["seconds"])
    data = np.column_stack(
        [
            item(s).reshape(n, -1)
            for s in (
                "level",
                "linear",
                "two",
                "four",
                "six",
                "bubbles",
                "U",
                "H",
                "target",
                "raw_d",
                "cert_d",
            )
        ]
    )
    return meta, data, item("xy"), alt, int(3 - a - b)


def inspect(q, r, xy, alt, out):
    ok = np.isfinite(q[:, 0])
    assert np.array_equal(ok, np.isfinite(r[:, 0]))
    state = q[ok]
    coarse = r[ok]
    return_at = state[:, 3] == 1
    resident = state[:, 3] == 0
    side = state[:, 3] == 2
    adverse = return_at & (state[:, 4] < state[:, 1] - 1.0e-6)
    same_exit = (state[:, 3] == coarse[:, 3]) & return_at
    reversed_before = state[:, 1] < 300.0
    result = {
        "rows": len(ok),
        "supported": len(state),
        "early_bad": int((state[:, 2] <= 0).sum()),
        "forwards": int((state[:, 0] > 0).sum()),
        "backwards": int((state[:, 0] < 0).sum()),
        "returns": int(return_at.sum()),
        "before_slack": int(adverse.sum()),
        "side": int(side.sum()),
        "resident": int(resident.sum()),
        "changes_during": int(reversed_before.sum()),
        "departure_mismatch": int((state[:, 3] != coarse[:, 3]).sum()),
        "max_exit_error_s": float(
            abs(state[:, 4] - coarse[:, 4])[same_exit].max(initial=0.0)
        ),
        "times": {},
    }
    worst = 0.0
    for j, t in enumerate(TIMES):
        index = 6 + 3 * j
        w = state[:, index : index + 3]
        v = coarse[:, index : index + 3]
        live = np.isfinite(w[:, 0])
        assert (
            np.isfinite(w[live]).all()
            and np.max(abs(w[live].sum(axis=1) - 1.0), initial=0.0) < 1.0e-8
        )
        pair = live & np.isfinite(v[:, 0])
        diff = np.linalg.norm((w[pair] - v[pair]) @ xy, axis=1)
        change = float(diff.max(initial=0.0))
        worst = max(worst, change)
        moved = w[:, out] * alt - state[:, 18]
        right = state[:, 1] > t + 1.0e-6
        # Keep the two possible failures distinct: an early exit through
        # the opening and an inside point with signed movement towards it.
        reverse_inside = live & right & (moved <= 0.0)
        earlier = adverse & (state[:, 4] <= t)
        result["times"][str(t)] = {
            "live": int(live.sum()),
            "still_sourced": int((live & right).sum()),
            "retreat": int(reverse_inside.sum()),
            "premature_exit": int(earlier.sum()),
            "before_slack_wrong": int((reverse_inside | earlier).sum()),
            "smallest_gain_m": float(np.min(moved[live & right]))
            if (live & right).any()
            else None,
            "max_error_m": change,
        }
    result["largest_error_m"] = worst
    return result


def audit(name):
    identity = read("currents")["records"][name]["archive"]
    path = ST / "lab" / identity["name"]
    assert digest(path) == identity["sha256"]
    with np.load(path, allow_pickle=False) as f:
        data = dict(f)
    times = data["seconds"]
    inputs = [prepare(data, k) for k in range(6)]
    packed = {"forcing_row": data["rows"], "seconds": times}
    report = {}
    for method, source in product(METHODS, SOURCES):
        tag = method + "_" + source
        items = {}
        for k, (meta, rows, xy, alt, out) in enumerate(inputs):
            fine = run(meta, rows, times, method, source, 0.25)
            coarse = run(meta, rows, times, method, source, 0.5)
            items[k + 25] = inspect(fine, coarse, xy, alt, out)
            packed[tag + "_" + str(k + 25)] = fine
        stats = {
            k: sum(x[k] for x in items.values())
            for k in (
                "rows",
                "supported",
                "forwards",
                "backwards",
                "early_bad",
                "returns",
                "before_slack",
                "side",
                "resident",
                "changes_during",
                "departure_mismatch",
            )
        }
        for key in ("max_exit_error_s", "largest_error_m"):
            stats[key] = max(x[key] for x in items.values())
        stats["early"] = {
            str(t): sum(
                q["times"][str(t)]["before_slack_wrong"] for q in items.values()
            )
            for t in TIMES
        }
        stats["passes"] = (
            not any(
                (
                    stats["early_bad"],
                    stats["departure_mismatch"],
                    stats["early"]["1.0"],
                    stats["early"]["7.5"],
                )
            )
            and stats["largest_error_m"] < 0.001
        )
        report[tag] = {**stats, "contacts": items}
        if method == "macro" or source == "axis":
            print(
                name,
                tag,
                stats["supported"],
                stats["early"],
                stats["before_slack"],
                stats["largest_error_m"],
                flush=True,
            )
    path = ST / "lab" / (name + "-paths.npz")
    with path.open("xb") as f:
        np.savez_compressed(f, **packed)
    return {
        "cases": report,
        "archive": {
            "name": path.name,
            "bytes": path.stat().st_size,
            "sha256": digest(path),
        },
    }


if __name__ == "__main__":
    lock("travel")
    tests = validation()
    print(tests, flush=True)
    save("travel", {"tests": tests, "grids": {name: audit(name) for name in SCENARIOS}})
