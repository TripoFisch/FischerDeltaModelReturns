"""Equilibrium, reversal and ordinary controls for the common-stage gated reservoir."""

import math
import json
from case216 import HERE, THETA, save, solver, geometry
from equilibrium import BOUND, setup, openings

FLOW = 1.0e-8
WATER = 1.0e-6


def error(left, right):
    return max(abs(x - y) for x, y in zip(left, right, strict=True))


def balance(pool, b, old, dt, h, q):
    delta = pool.delta(b, old[0] - b, h)
    return math.fsum(
        [delta, dt * THETA * math.fsum(q), -dt * (1.0 - THETA) * math.fsum(old[1:4])]
    )


def bracket(f, a, c):
    """Return the better of the last two values, never extrapolate."""
    low = f(a)
    high = f(c)
    assert low[0] < 0 < high[0]
    for count in range(1, 161):
        z = (a + c) / 2.0
        if z == a or z == c:
            break
        value = f(z)
        if value[0] == 0:
            return (*value, count)
        if value[0] > 0:
            c = z
            high = value
        else:
            a = z
            low = value
    assert math.nextafter(a, c) == c
    return (*min((low, high), key=lambda x: abs(x[0])), count)


def direct(pool, b, old, dt):
    """Ordinary absolute stage with exactly the native flow-law values."""

    def f(z):
        q = pool.native(z, b)
        r = (
            pool.volume(z)
            - old[-1]
            + dt * (THETA * sum(q) - (1.0 - THETA) * sum(old[1:4]))
        )
        return r, z - b, q

    return bracket(f, b - BOUND, b + BOUND)


def relative(pool, b, old, dt):
    """Still a bracket, but evaluate the actual difference, not rounded absolute stage."""

    def f(h):
        q = [
            math.copysign(math.sqrt(abs(qq)), qq)
            for qq, _, _ in pool.relative_law(h, b)
        ]
        return balance(pool, b, old, dt, h, q), h, q

    return bracket(f, -BOUND, BOUND)


def transformed(pool, b, old, dt):
    """Safeguarded Newton with head = s * abs(s). Avoid a singular derivative at rest."""

    def f(s):
        h = s * abs(s)
        q = []
        slopes = []
        for _, w, base, _, count, cf, cb, of, ob in pool.devices:
            if b < base:
                q.append(0.0)
                continue
            c = w * count * math.sqrt(2.0 * 9.81) * (cf * of if s >= 0 else cb * ob)
            q.append(c * s * (b - base + max(0.0, h)))
            slopes.append(c * (b - base + 3.0 * max(0.0, h)))
        r = balance(pool, b, old, dt, h, q)
        slope = 2.0 * abs(s) * pool.area(b + h) + dt * THETA * sum(slopes)
        assert slope > 0
        return r, h, q, slope

    a = -math.sqrt(BOUND)
    c = -a
    assert f(a)[0] < 0 < f(c)[0]
    s = 0.0
    for count in range(1, 101):
        r, h, q, slope = f(s)
        if abs(r) < 1.0e-10:
            break
        if r > 0:
            c = s
        else:
            a = s
        next_s = s - r / slope
        if next_s == s:
            break
        s = next_s if a < next_s < c else 0.5 * (a + c)
    else:
        raise AssertionError("No transformed root")
    return r, h, q, count


def metrics(pool, b, old, dt, h, q, truth):
    ref, dev, _ = truth
    different = error(dev, q)
    opening_error = error(openings(dev), openings(q))
    net_error = abs(math.fsum(q) - math.fsum(dev))
    flow_error = max(different, opening_error, net_error)
    closure = balance(pool, b, old, dt, h, q)
    rounding = pool.native(b + h, b)
    return dict(
        head=h,
        opening_inflow=openings(q),
        closure=closure,
        device_error=different,
        opening_error=opening_error,
        net_error=net_error,
        head_error=h - ref,
        law_after_rounding=error(openings(q), openings(rounding)),
        net_law_after_rounding=abs(sum(q) - sum(rounding)),
        rounded_head=(b + h) - b,
        rounded_stage_closure=balance(pool, b, old, dt, (b + h) - b, q),
        passed=abs(closure) < WATER and flow_error < FLOW,
    )


def evaluate(pool, b, old, dt):
    pool.active(b)
    truth = pool.exact(b, old, dt)
    ref, dev, res = truth
    methods = {}
    for method in [direct, relative, transformed]:
        reported, h, q, n = method(pool, b, old, dt)
        methods[method.__name__] = dict(
            **metrics(pool, b, old, dt, h, q, truth),
            iterations=n,
            internal_residual=reported,
        )
    # Check whether any adjacent binary64 level can close the same water budget.
    z = b + ref
    candidates = [math.nextafter(z, -math.inf), z, math.nextafter(z, math.inf)]
    loss = [
        abs(balance(pool, b, old, dt, x - b, pool.native(x, b))) for x in candidates
    ]
    return dict(
        boundary=b,
        dt=dt,
        prior_head=old[0] - b,
        prior_inflows=old[1:4],
        prior_total=sum(old[1:4]),
        reference_head=ref,
        reference_inflow=openings(dev),
        reference_closure=res,
        reversed=bool(sum(old[1:4]) * sum(dev) > 0),
        one_ulp=math.ulp(b),
        first_above_flow=sum(pool.native(math.nextafter(b, math.inf), b)),
        rounded_closure_min=min(loss),
        methods=methods,
    )


def controls(pool, geom):
    """Equilibrium and both directions of flow, from 1 binary step to two centimetres."""
    b = 2.4933
    dt = 150
    results = []
    for x in [0.0, math.ulp(b), 1.0e-12, 1.0e-8, 1.0e-5, 0.02]:
        for h in [0.0] if x == 0 else [-x, x]:
            z = b + h
            dev = pool.native(z, b)
            old = [z] + openings(dev) + dev + [pool.volume(z)]
            r = evaluate(pool, b, old, dt)
            comparison = {}
            # These isolated restarts are synthetic, not a modification of a historical run.
            for tol in (1.0e-4, 1.0e-8):
                test = solver(geom, [b], dt, tol, b, old[:-1])
                label = str(tol)
                try:
                    n = test.step([], [])
                except ValueError as exc:
                    assert "no convergence" in str(exc)
                    comparison[label] = dict(status="failed", reason=str(exc))
                    continue
                state = test.elements()
                if n != 1:
                    comparison[label] = dict(status="subdivided", parts=n)
                    continue
                comparison[label] = dict(
                    status="one",
                    inflow=state[1:4],
                    head=state[0] - b,
                    opening_error=error(r["reference_inflow"], state[1:4]),
                    budget=state[-1]
                    - old[-1]
                    - dt * (THETA * sum(state[1:4]) + (1.0 - THETA) * sum(old[1:4])),
                )
            results.append(dict(**r, native=comparison))
    return results


def run():
    pool, cases = setup()
    slopes = json.loads((HERE / "slopes.json").read_bytes())
    results = []
    for case, trial in zip(cases, slopes, strict=True):
        b = case["boundary"]
        old = case["prior"]
        dt = case["dt"]
        assert dt == trial["dt"] and case["tol"] == trial["tol"]
        # The final failed iteration is on the very first recursively shortened attempt.
        assert all(not t["success"] for t in trial["nominal_halves"].values())
        small = trial["nominal_halves"]["4"]
        assert small["head"] == case["failed_iterate"][0] - b
        assert format(small["last_change"], ".3e") == format(
            trial["reported_change"], ".3e"
        )
        assert trial["diagnostic_disagreement"] < 1.0e-16
        samples = {}
        for key, t in [("full", dt), ("small", dt / 16)]:
            r = evaluate(pool, b, old, t)
            truth = pool.exact(b, old, t)
            diagnostics = {}
            for name, values in trial["ablation"].items():
                test = values[key]
                diagnostics[name] = metrics(
                    pool, b, old, t, test["head"], test["final_device"], truth
                )
            samples[key] = dict(**r, updates=diagnostics)
        results.append(dict(dt=dt, tol=case["tol"], **samples))
    ctrl = controls(pool, geometry())
    groups = {
        "full": [r["full"] for r in results],
        "small": [r["small"] for r in results],
        "ctrl": ctrl,
    }
    for k, group in groups.items():
        print(k, "reversals", sum(r["reversed"] for r in group))
        for label in ["methods", "updates"]:
            for method in group[0].get(label, {}):
                m = [r[label][method] for r in group]
                print(
                    k,
                    method,
                    sum(x["passed"] for x in m),
                    *[
                        format(max(abs(x[j]) for x in m), ".6g")
                        for j in [
                            "opening_error",
                            "net_error",
                            "closure",
                            "law_after_rounding",
                        ]
                    ],
                    max(x.get("iterations", 0) for x in m),
                )
    for j, r in enumerate(groups["full"]):
        print(
            "case",
            j,
            r["reference_head"],
            r["reference_inflow"],
            r["rounded_closure_min"],
        )
    for r in ctrl:
        print(
            "control",
            r["prior_head"],
            r["reference_head"],
            [
                (k, v["status"], format(v.get("opening_error", 0), ".3g"))
                for k, v in r["native"].items()
            ],
        )
    save(
        dict(
            historical=results,
            controls=ctrl,
            targets=dict(flow_m3s=FLOW, closure_m3=WATER),
        ),
        "balance.json",
    )


if __name__ == "__main__":
    run()
