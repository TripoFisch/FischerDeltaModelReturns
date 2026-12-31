"""Conservative two-lane perturbations of a prescribed channel, independent of geography."""

from dataclasses import dataclass
from math import expm1, isfinite


@dataclass(frozen=True)
class Support:
    """The operator stays off unless the required geometry, datum and support all pass."""

    datum: str
    mapped: bool
    fine: bool
    sections: int
    stations: tuple[float, ...]

    def reason(self):
        if self.datum != "NAVD88 m":
            return "unverified stage datum"
        if not self.mapped:
            return "missing water map"
        if not self.fine:
            return "no fine terrain"
        if not self.sections or len(self.stations) < max(3, self.sections * 0.5):
            return "insufficient two-sided coverage"
        if (
            len(self.stations) > self.sections
            or not all(isfinite(x) and x > 0 for x in self.stations)
            or any(a >= b for a, b in zip(self.stations, self.stations[1:]))
        ):
            return "invalid transect order"
        if any(b - a > 250 for a, b in zip(self.stations, self.stations[1:])):
            return "internal survey gap"
        return ""


@dataclass(frozen=True)
class Lane:
    """State for one passive tracer, in volume times concentration."""

    left_fraction: float
    left_load: float
    right_load: float

    @classmethod
    def mixed(cls, p, volume, c):
        if not 0 < p < 1 or not volume > 0 or not c >= 0 or not isfinite(volume * c):
            raise ValueError("Invalid initial condition")
        return cls(p, p * volume * c, (1 - p) * volume * c)

    def values(self, volume):
        left = self.left_load / (self.left_fraction * volume)
        right = self.right_load / ((1 - self.left_fraction) * volume)
        if not min(left, right) >= 0 or not isfinite(left + right):
            raise ValueError("Invalid lane concentration")
        return left, right


@dataclass(frozen=True)
class Step:
    dt: float
    v0: float
    v1: float
    target: float
    through: float
    flow_share: float
    capacity: float


def readout(mean, left, right, qualified_side=None):
    """Observation operator only. No choice of readout can change either load."""
    if qualified_side == "left":
        return left
    if qualified_side == "right":
        return right
    return mean


def relative(a, b):
    return abs(a - b) / max(1.0, abs(b))


def solve(state, step, c0, c1, incoming, rule):
    """One symmetric through-flow perturbation followed by conservative lateral transfer.

    The prescribed channel is the parent budget. The through-flow perturbation has zero
    sum. A paired external face has the parent's flux-weighted mean by construction.
    All other changes in the parent load are shared by storage fraction. This conditional
    experiment has neither independent lane momentum nor a feedback to the parent.
    """
    dt, v0, v1, target, q, k, capacity = (
        step.dt,
        step.v0,
        step.v1,
        step.target,
        step.through,
        step.flow_share,
        step.capacity,
    )
    if not (
        dt > 0
        and min(v0, v1) > 0
        and 0 < target < 1
        and 0 < k < 1
        and min(q, capacity, c0, c1) >= 0
    ):
        raise ValueError("Invalid flux or wet support")
    if not all(map(isfinite, (dt, v0, v1, q, capacity, c0, c1))):
        raise ValueError("Nonfinite input")
    if rule not in ("sealed", "redistribute", "exchange"):
        raise ValueError("Unknown lateral transfer rule")
    p = state.left_fraction
    if relative(state.left_load + state.right_load, v0 * c0) > 1e-10:
        raise ValueError("Initial load mismatch")
    v = (v0 + v1) * 0.5
    mean = (c0 + c1) * 0.5
    # D is the left excess load above its share of the parent inventory.
    # Its opposite is the right excess. With incoming concentration b and either
    # sign of longitudinal flow, D' = Q[(k-p)(b-C) - k(1-k)D/(Vp(1-p))].
    # Exact integration over constant midpoint coefficients avoids a stiff update.
    d = state.left_load - p * v0 * c0
    delta = 0.0
    if incoming is not None and q > 0:
        if not (isfinite(incoming) and incoming >= 0):
            raise ValueError("Invalid upstream tracer")
        rate = q * k * (1 - k) / (v * p * (1 - p))
        equilibrium = v * p * (1 - p) * (k - p) * (incoming - mean) / (k * (1 - k))
        delta = (equilibrium - d) * (-expm1(-dt * rate))
    change = v1 * c1 - v0 * c0
    left = state.left_load + p * change + delta
    right = state.right_load + (1 - p) * change - delta
    if min(left, right) < 0:
        raise ValueError("Negative load after longitudinal transport")
    # Signed cross-flow, positive left to right. The opening limits the water volume.
    # At a closed divider both the lateral flux and the change in share are zero.
    budget = 0.0 if rule == "sealed" else capacity * dt
    sent = max(-budget, min((p - target) * v1, budget))
    donor = left / (p * v1) if sent >= 0 else right / ((1 - p) * v1)
    transferred = sent * donor
    left -= transferred
    right += transferred
    p1 = p - sent / v1
    # At most the remaining velocity budget, split equally into the two directions.
    paired = (budget - abs(sent)) * 0.5 if rule == "exchange" else 0.0
    if paired > 0:
        mixed = (left - p1 * (left + right)) * (-expm1(-paired / (v1 * p1 * (1 - p1))))
        left -= mixed
        right += mixed
    state1 = Lane(p1, left, right)
    a, b = state1.values(v1)
    # Difference preserved, but the representative discharge-weighted face mean is c1.
    face_a = c1 + (1 - k) * (a - b)
    face_b = c1 - k * (a - b)
    if min(face_a, face_b) < 0:
        raise ValueError("Negative face concentration")
    errors = (
        relative((p * v1 - sent) + ((1 - p) * v1 + sent), v1),
        relative(left + right, v1 * c1),
        relative(k * face_a + (1 - k) * face_b, c1),
    )
    if max(errors) > 1e-10:
        raise ValueError("Budget does not close")
    return state1, sent, paired, errors
