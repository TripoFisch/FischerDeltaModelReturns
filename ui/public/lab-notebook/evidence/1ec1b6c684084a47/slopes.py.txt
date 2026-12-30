"""Diagnose linearization terms. This does not change the native executable."""

from equilibrium import setup, openings, FLOOR
from case216 import THETA, save
import math, re


def iterate(pool, b, old, dt, tol, local, floor):
    """Eliminate the affine device rows to one linear update at known node levels."""
    pool.active(b)
    x = old[0] - b if local else old[0]
    q = old[4:-1]
    into = old[1:4]
    old_total = sum(into)
    prior = old[0] - b
    assert pool.volume(old[0]) == old[-1]
    history = []
    for i in range(1, 41):
        law = pool.relative_law(x, b) if local else pool.law(x, b)
        u = []
        v = []
        for d, (qq, slope, opened) in zip(q, law, strict=True):
            if not opened:
                u.append(-d)
                v.append(0.0)
                continue
            alpha = 2.0 * max(abs(d), math.sqrt(abs(qq)), floor)
            if alpha == 0:
                raise ArithmeticError("singular zero-flow diagnostic")
            u.append((qq - d * abs(d)) / alpha)
            v.append(slope / alpha)
        vol = pool.delta(b, prior, x) if local else pool.volume(x) - old[-1]
        current = x + b if local else x
        # Into = -sum(device flows). Eliminate the node-opening constraints.
        gap = (
            vol / dt
            + THETA * sum(d + c for d, c in zip(q, u, strict=True))
            - (1 - THETA) * old_total
        )
        dx = -gap / (pool.area(current) / dt + THETA * sum(v))
        dq = [a + c * dx for a, c in zip(u, v, strict=True)]
        q = [a + c for a, c in zip(q, dq, strict=True)]
        new_into = openings(q)
        diffs = [a - c for a, c in zip(new_into, into, strict=True)]
        change = max(map(abs, [dx] + diffs + dq))
        x += dx
        into = new_into
        if i in (1, 5, 10, 20, 30, 40) or change < tol:
            history.append([i, change, diffs[0], diffs[1], x if local else x - b])
        if change < tol:
            break
    return dict(
        success=change < tol,
        steps=i,
        last_change=change,
        history=history,
        head=x if local else x - b,
        final_device=q,
        final_opening=into,
    )


def run():
    pool, cases = setup()
    results = []
    for case in cases:
        b = case["boundary"]
        old = case["prior"]
        dt = case["dt"]
        tol = case["tol"]
        target = float(re.search(r"last change (\S+),", case["error"])[1])
        final = case["failed_iterate"]
        end = final[0] - b
        print("native", dt, tol, target, end)
        trial = {}
        for k in range(5):
            size = dt / (2**k)
            test = iterate(pool, b, old, size, tol, False, FLOOR)
            trial[k] = test
        print(
            "halvings",
            [
                (
                    k,
                    t["success"],
                    format(t["last_change"], ".5g"),
                    format(t["head"], ".5g"),
                )
                for k, t in trial.items()
            ],
        )
        full = {}
        for key, local, floor in [
            ("original", False, FLOOR),
            ("relative", True, FLOOR),
            ("diagnostic", False, 0),
            ("relative_diagnostic", True, 0),
        ]:
            final_step = iterate(pool, b, old, dt / 16, tol, local, floor)
            first = iterate(pool, b, old, dt, tol, local, floor)
            full[key] = dict(full=first, small=final_step)
        print(
            "full",
            [
                (k, v["full"]["steps"], format(v["full"]["last_change"], ".4g"))
                for k, v in full.items()
            ],
        )
        small = trial[4]
        mismatch = max(
            abs(x - y)
            for x, y in zip(
                small["final_device"] + small["final_opening"],
                final[4:-1] + final[1:4],
                strict=True,
            )
        )
        print("matches", mismatch, small["head"] == end)
        results.append(
            dict(
                dt=dt,
                tol=tol,
                nominal_halves=trial,
                ablation=full,
                diagnostic_disagreement=mismatch,
                reported_change=target,
            )
        )
    save(results, "slopes.json")


if __name__ == "__main__":
    run()
