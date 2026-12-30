"""Independent analytic predictions and ordinary controls. No forecast inputs."""

from pathlib import Path
from dataclasses import replace, asdict
import json, hashlib, math
import fdmr_py
from trajectories import weighted, inflow, THETA
from local_event import Uniform, Opening, Conditions, attempt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CONFIG = {
    "orifice": Opening(1.0e6, 0.0, orifice=50.0),
    "asymmetric": Opening(1.0e6, 0.0, (0, 5.0, -2.0, 9999.0, 2.0, 0.8, 0.6, 1.0, 1.0)),
    "breach": Opening(1.0e6, 0.5, (0, 50.0, -1.0, 9999.0, 1.0, 0.4, 0.4, 1.0, 1.0)),
}
RELATIVE = (0.125, 0.5, 0.999, 1.0, 1.001, 1.2, 1.5, 3.0)
FIXED = (75.0, 150.0, 300.0)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, record):
    path = HERE / name
    data = json.dumps(record, indent=1, sort_keys=True, allow_nan=False) + "\n"
    if path.exists():
        assert path.read_text() == data
    else:
        with path.open("x") as f:
            f.write(data)


def pinned():
    if not __debug__:
        raise RuntimeError("Assertions required")
    assert (
        sha(HERE / "plan.json")
        == "24bcdd5f6d532a3a3c5812992c694b27458d7da8fcea6a7f28006965073285e9"
    )
    for k, v in json.loads((HERE / "plan.json").read_bytes())["inputs"].items():
        assert sha(ROOT / k) == v, k


def support(p):
    return Conditions((p.boundary,) * 3, True, True, True, True, True)


def truth(p, h, dt):
    """Closed solution independent of the previous segment integration and time inversion."""
    positive = h > 0
    root = math.sqrt(abs(h))
    coeff = math.sqrt(19.62)
    if p.orifice:
        k = coeff * p.orifice
        depth = None
    else:
        _, width, base, _, count, cf, cb, of, ob = p.device
        k = coeff * width * count * (cf * of if positive else cb * ob)
        depth = p.boundary - base
    if positive and depth is not None:
        # Draining pool over weir, x=sqrt(h), dx/dt = -k*(depth+x^2)/(2 A).
        scale = math.sqrt(depth)
        a0 = math.atan(root / scale)
        rate = k * scale / (2 * p.area)
        arrival = a0 / rate
        x = scale * math.tan(max(a0 - rate * dt, 0.0)) if dt < arrival else 0.0
        q = -k * (depth + x * x) * x
    else:
        # Below the exterior, or through a fixed orifice, sqrt(|h|) is linear until zero.
        v = k * (depth if depth is not None else 1.0)
        arrival = 2 * p.area * root / v
        x = max(root - v * dt / (2 * p.area), 0.0) if dt < arrival else 0.0
        q = (-1 if positive else 1) * v * x
    end = (1 if positive else -1) * x * x
    return arrival, end, q, p.area * (end - h)


def shape(spec):
    return lambda h, q, dt: attempt(spec, support(spec), h, q, dt)


def negative():
    p = CONFIG["asymmetric"]
    h = 0.02
    c = support(p)
    old = inflow(Uniform(p), p.boundary, h)
    cases = {
        "unknown": (p, None, h, old),
        "missing": (p, replace(c, levels=()), h, old),
        "not certified": (p, replace(c, prescribed_and_fixed=False), h, old),
        "unequal": (p, replace(c, levels=(0.0, 0.01)), h, old),
        "changing between equal samples": (
            p,
            replace(c, levels=(0.0, 0.01, 0.0)),
            h,
            old,
        ),
        "dynamic": (p, replace(c, isolated_storage=False), h, old),
        "operation": (p, replace(c, fixed_operation=False), h, old),
        "external": (p, replace(c, other_forcing_absent=False), h, old),
        "kinetic": (p, replace(c, no_velocity_head=False), h, old),
        "closed": (replace(p, device=p.device[:-1] + (0.0,)), c, h, old),
        "moving across crest": (
            replace(p, device=p.device[:2] + (0.01,) + p.device[3:]),
            c,
            h,
            old,
        ),
        "capped": (replace(p, device=p.device[:3] + (2.0,) + p.device[4:]), c, h, old),
        "pipe": (replace(p, device=(1,) + p.device[1:]), c, h, old),
        "wrong direction": (p, c, h, -old),
        "rest mismatch": (p, c, 0.0, old),
        "incoming magnitude": (p, c, h, 0.75 * old),
        "bad level": (p, c, math.nan, old),
        "no opening": (replace(p, device=()), c, h, old),
        "no storage": (replace(p, area=0.0), c, h, old),
    }
    return {name: attempt(*v, 300.0) for name, v in cases.items()}


def case(p, h, dt):
    model = Uniform(p)
    q0 = inflow(model, p.boundary, h)
    stop, H, Q, V = truth(p, h, dt)
    event = shape(p)(h, q0, dt)
    ideal = dt >= stop
    assert event["status"] != "unsupported"
    arrival = event["arrival"]
    assert abs(arrival - stop) < max(1.0e-7, 1.0e-9 * stop)
    original = weighted(model, p.boundary, h, q0, dt, THETA)
    implicit = weighted(model, p.boundary, h, q0, dt, 1.0)
    crossed = original["sign_reversed"]
    # A crossing-only event and simple endpoint clipping have distinct water contracts.
    crossing_net = -p.area * h if crossed else original["signed_volume"]
    clipped_net = dt * (1.0 - THETA) * q0 if crossed else original["signed_volume"]
    clip_head = 0.0 if crossed else original["head"]
    unchanged = event["status"] == "ordinary" and (
        event["head"],
        event["inflow"],
        event["net"],
    ) == (original["head"], original["inflow"], original["signed_volume"])
    repeated = None
    if event["status"] == "settled":
        second = shape(p)(event["head"], event["inflow"], dt)
        repeated = (
            second["status"] == "settled"
            and second["net"] == second["head"] == second["inflow"] == 0.0
        )
    return dict(
        dt=dt,
        settled=ideal,
        arrival=stop,
        arrival_error=arrival - stop,
        head=H,
        flow=Q,
        volume=V,
        triggered=event["status"] == "settled",
        event_head=event["head"],
        event_flow=event["inflow"],
        event_net=event["net"],
        event_budget=event["net"] - p.area * (event["head"] - h),
        unchanged=unchanged,
        repeated=repeated,
        reversed=crossed,
        baseline_error=original["signed_volume"] - V,
        clipped_budget=clipped_net - p.area * (clip_head - h),
        crossing_error=crossing_net - V,
        implicit_error=implicit["signed_volume"] - V,
    )


def run():
    pinned()
    records = []
    law = []
    for k, p in CONFIG.items():
        for h in (0.0, -1.0e-12, 1.0e-12, -1.0e-5, 1.0e-5, -0.02, 0.02):
            stop = truth(p, h, 0.0)[0]
            if p.device:
                z = p.boundary + h
                native = -fdmr_py.gate_device_flow(p.device, z, p.boundary)
                converted = inflow(Uniform(p), p.boundary, z - p.boundary)
                assert abs(native - converted) < 1.0e-10
                law.append([k, h, native, converted])
            durations = [(None, t) for t in FIXED]
            if stop:
                durations.extend((f, f * stop) for f in RELATIVE)
            for f, t in durations:
                records.append(dict(case=k, head0=h, ratio=f, **case(p, h, t)))
    rejected = negative()
    assert all(v["status"] == "unsupported" and len(v) == 2 for v in rejected.values())
    assert len(records) == 207
    result = dict(
        config={k: asdict(p) for k, p in CONFIG.items()},
        negative=rejected,
        rows=records,
        native=law,
    )
    save("matrix.json", result)
    for name in CONFIG:
        rows = [r for r in records if r["case"] == name]
        print(
            name,
            len(rows),
            "arrivals",
            sum(r["settled"] for r in rows),
            "accepted",
            sum(r["triggered"] for r in rows),
            "wrong",
            sum(r["settled"] != r["triggered"] for r in rows),
            "crossed",
            sum(r["reversed"] for r in rows),
            "unchanged",
            sum(r["unchanged"] for r in rows),
            "clip failed",
            sum(abs(r["clipped_budget"]) > 1.0e-6 for r in rows),
        )
        print(
            "worst",
            *[
                max(abs(r[label]) for r in rows)
                for label in (
                    "arrival_error",
                    "event_budget",
                    "clipped_budget",
                    "baseline_error",
                    "crossing_error",
                    "implicit_error",
                )
            ],
        )
    return result


if __name__ == "__main__":
    run()
