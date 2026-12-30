"""Guarded local event for an isolated, uniformly floored storage element. Offline only."""

from dataclasses import dataclass
import math
from equilibrium import BOUND, G, Pool
from trajectories import inflow, weighted, THETA
from relax import Relaxation


@dataclass(frozen=True)
class Conditions:
    # These facts must be supplied from the full interval, never guessed
    # merely from matching sampled endpoints.
    levels: tuple
    prescribed_and_fixed: bool
    isolated_storage: bool
    fixed_operation: bool
    other_forcing_absent: bool
    no_velocity_head: bool


@dataclass(frozen=True)
class Opening:
    area: float
    boundary: float
    device: tuple = ()
    orifice: float = 0.0


class Uniform(Pool):
    """Reuse the submerged-weir relation, or use a constant-area orifice."""

    def __init__(self, spec):
        self.spec = spec
        self.z = [spec.boundary - 1.0, spec.boundary + 1.0]
        self.a = [spec.area, spec.area]
        self.v = [0.0, 2.0 * spec.area]
        self.devices = [spec.device] if spec.device else []

    def relative_law(self, h, b):
        if self.spec.orifice > 0.0:
            conductance = 2.0 * G * self.spec.orifice**2
            return [(conductance * h, conductance, True)]
        return super().relative_law(h, b)

    def arrival(self, h):
        if self.spec.orifice > 0.0:
            # The separation integral for the orifice has constant integrand.
            return (
                2.0
                * self.spec.area
                * math.sqrt(abs(h))
                / (self.spec.orifice * math.sqrt(2.0 * G))
            )
        return Relaxation(self, self.spec.boundary, h).travel(0.0)


def unsupported(spec, provided, h, previous, dt):
    """Fail closed before applying any local zero-inertia assumption."""
    if (
        not isinstance(provided, Conditions)
        or provided.prescribed_and_fixed is not True
    ):
        return "support not certified"
    if not provided.levels or any(z != spec.boundary for z in provided.levels):
        return "unequal or changing exterior levels"
    if provided.isolated_storage is not True:
        return "connected dynamics"
    if provided.fixed_operation is not True:
        return "operational transition"
    if provided.other_forcing_absent is not True:
        return "source or sink"
    if provided.no_velocity_head is not True:
        return "velocity head"
    values = (spec.area, spec.boundary, spec.orifice, *spec.device, h, previous, dt)
    if any(not math.isfinite(x) for x in values):
        return "nonfinite"
    if spec.area <= 0.0 or dt <= 0.0 or abs(h) >= BOUND:
        return "storage or bounds"
    if bool(spec.device) == (spec.orifice > 0.0) or spec.orifice < 0.0:
        return "unknown opening"
    if spec.device:
        if len(spec.device) != 9:
            return "unknown device"
        shape, w, base, height, count, a, b, of, ob = spec.device
        if (
            shape != 0
            or min(w, height, count, a, b, of, ob) <= 0.0
            or max(of, ob) > 1.0
        ):
            return "inactive or unknown device"
        if (
            not base < spec.boundary - BOUND
            or not spec.boundary + BOUND < base + height
        ):
            return "possible threshold crossing"
    if h == 0.0 and previous != 0.0:
        return "unresolved motion at rest"
    if h != 0.0 and (previous == 0.0 or (previous > 0.0) == (h > 0.0)):
        return "incoming direction"
    model = Uniform(spec)
    expected = inflow(model, spec.boundary, h)
    if not math.isclose(previous, expected, rel_tol=1.0e-12, abs_tol=0.0):
        return "unresolved initial flux"
    return None


def attempt(spec, provided, h, previous, dt):
    """Return an event or refusal. A regular step retains the original discrete solution."""
    reason = unsupported(spec, provided, h, previous, dt)
    if reason:
        return dict(status="unsupported", reason=reason)
    model = Uniform(spec)
    t = model.arrival(h)
    if not math.isfinite(t):
        return dict(status="unsupported", reason="nonfinite arrival")
    # The equality case is counted up to rounding of the closed-form integral.
    if t - dt > 16.0 * max(math.ulp(dt), math.ulp(t)):
        r = weighted(model, spec.boundary, h, previous, dt, THETA)
        return dict(
            status="ordinary",
            arrival=t,
            head=r["head"],
            inflow=r["inflow"],
            net=r["signed_volume"],
        )
    # The volume and endpoint are separate parts of a proposed transport contract.
    # No continuation of flow after reaching the fixed stage.
    return dict(
        status="settled",
        arrival=t,
        head=0.0,
        inflow=0.0,
        net=model.delta(spec.boundary, h, 0.0),
    )
