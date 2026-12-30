"""Compare the same continuous reservoir with two discrete endpoint rules."""

from pathlib import Path
import hashlib, json, math
from equilibrium import BOUND, setup
from case216 import THETA
from relax import Relaxation

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PREVIOUS = HERE.parent / "hope216_equilibrium_20261230"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, record):
    p = HERE / name
    data = json.dumps(record, sort_keys=True, indent=2, allow_nan=False) + "\n"
    if p.exists():
        assert data == p.read_text()
    else:
        with p.open("x") as f:
            f.write(data)


def pinned():
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert (
        sha(HERE / "plan.json")
        == "5a3f9bc2b6d90a5f9658a21a0b571252662537476c15d7a1e4732222d7eb0c28"
    )
    for key, value in json.loads((HERE / "plan.json").read_bytes())["inputs"].items():
        assert sha(ROOT / key) == value, key


def inflow(pool, b, h):
    """Sum oriented device inflows at a given local head."""
    return -math.fsum(
        math.copysign(math.sqrt(abs(qq)), qq) for qq, _, _ in pool.relative_law(h, b)
    )


def weighted(pool, b, h0, q0, dt, theta):
    """Implicit root on local head without changing the installed solver."""

    def state(h):
        q = inflow(pool, b, h)
        dv = pool.delta(b, h0, h)
        net = math.fsum([(1.0 - theta) * q0, theta * q]) * dt
        return dv - net, q, dv, net

    a = -BOUND
    c = BOUND
    assert state(a)[0] < 0 < state(c)[0]
    for _ in range(220):
        x = 0.5 * (a + c)
        f = state(x)[0]
        if f == 0:
            break
        if x in (a, c):
            x = min((a, c), key=lambda h: abs(state(h)[0]))
            break
        if f < 0:
            a = x
        else:
            c = x
    else:
        raise AssertionError("Bracket did not converge")
    residual, q, dv, net = state(x)
    assert abs(residual) < 1.0e-6
    gross = dt * ((1.0 - theta) * abs(q0) + theta * abs(q))
    return dict(
        head=x,
        inflow=q,
        volume=dv,
        mean_inflow=net / dt,
        residual=residual,
        opposing_weights=gross,
        sign_reversed=q * q0 < 0,
        signed_volume=net,
        opposed_amount=max(0.0, gross - abs(net)),
    )


def trial(pool, record):
    h0 = record["prior_head"]
    dt = record["dt"]
    b = record["boundary"]
    q0 = record["prior_total"]
    ref = Relaxation(pool, b, h0).state(dt)
    projected = inflow(pool, b, h0)
    assert abs(projected - ref["initial_flow"]) < 1.0e-10
    result = dict(
        dt=dt,
        boundary=b,
        prior_head=h0,
        prior_total=q0,
        projected=projected,
        continuous=ref,
        prior_discrepancy=q0 - projected,
    )
    for key, q, theta in [
        ("stored", q0, THETA),
        ("recomputed", projected, THETA),
        ("implicit", projected, 1.0),
    ]:
        r = weighted(pool, b, h0, q, dt, theta)
        if key == "stored":
            assert abs(r["inflow"] - sum(record["reference_inflow"])) < 1.0e-8
            assert abs(r["head"] - record["reference_head"]) < 1.0e-14
        result[key] = dict(
            **r,
            closed_end_error=r["inflow"] - ref["inflow"],
            storage_error=r["volume"] - ref["volume"],
            head_error=r["head"] - ref["head"],
        )
    return result


def refinement(pool, row):
    b = row["boundary"]
    dt = row["dt"]
    h0 = row["prior_head"]
    exact = Relaxation(pool, b, h0).state(dt)
    results = []
    for n in (1, 2, 4, 8, 16, 32):
        for theta in (THETA, 1.0):
            q = inflow(pool, b, h0)
            h = h0
            net = []
            for _ in range(n):
                st = weighted(pool, b, h, q, dt / n, theta)
                h = st["head"]
                q = st["inflow"]
                net.append(st["signed_volume"])
            mass = pool.delta(b, h0, h)
            assert abs(math.fsum(net) - mass) < 1.0e-6
            results.append(
                dict(
                    n=n,
                    theta=theta,
                    head=h,
                    flow=q,
                    volume=mass,
                    storage_error=mass - exact["volume"],
                    head_error=h - exact["head"],
                    flow_error=q - exact["inflow"],
                    budget=math.fsum(net) - mass,
                )
            )
    return dict(start=h0, reference=exact, refinements=results)


def run():
    pinned()
    pool, cases = setup()
    prior = json.loads((PREVIOUS / "balance.json").read_bytes())
    assert len(cases) == len(prior["historical"]) == 6 and len(prior["controls"]) == 11
    result = {}
    for name in ["full", "small"]:
        result[name] = [
            dict(**trial(pool, x[name]), tol=x["tol"]) for x in prior["historical"]
        ]
    result["controls"] = [trial(pool, x) for x in prior["controls"]]
    result["ordinary"] = [
        refinement(pool, x) for x in prior["controls"] if abs(x["prior_head"]) > 0.01
    ]
    assert len(result["ordinary"]) == 2
    for name in ["full", "small", "controls"]:
        print(name)
        for r in result[name]:
            print(
                *[
                    format(x, ".5g")
                    for x in (
                        r["prior_head"],
                        r["continuous"]["settling_seconds"],
                        r["continuous"]["volume"],
                        r["stored"]["inflow"],
                        r["stored"]["opposing_weights"],
                        r["stored"]["storage_error"],
                        r["implicit"]["storage_error"],
                    )
                ]
            )
    for row in result["ordinary"]:
        print(
            "regular",
            row["start"],
            *[format(t["storage_error"], ".5g") for t in row["refinements"]],
        )
    save("trajectories.json", result)
    return result


if __name__ == "__main__":
    run()
