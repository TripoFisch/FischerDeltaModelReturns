"""A single through-flow with measured and idealized opening variants."""

from dataclasses import dataclass

from geometry import A0, BEAM_NAP_M, PHYSICAL, SHARE, W


@dataclass(frozen=True)
class Opening:
    width: float = 1800.0
    area: float = 13500.0
    cap: float | None = None
    gain: float = 0.82
    head: str | None = None

    def configure(self, g):
        sill = -self.area / self.width
        g.update(
            width_m=self.width,
            sill=sill,
            open_coef=self.gain,
            open_height_m=(100.0 if self.cap is None else self.cap - sill),
        )


WIDTH = float(W.sum())
PRIMARY = Opening(WIDTH, A0, BEAM_NAP_M)
CASES = {
    "current": None,
    "beam": Opening(cap=BEAM_NAP_M),
    "area": Opening(WIDTH, A0),
    "geometry": PRIMARY,
    "coefficient": Opening(gain=1.0),
    "unit": Opening(WIDTH, A0, BEAM_NAP_M, 1.0),
    "local": Opening(WIDTH, A0, BEAM_NAP_M, 0.92),
    "larger": Opening(WIDTH, 17900.0, BEAM_NAP_M, 1.0),
    "lower": Opening(WIDTH, A0 + 0.10 * WIDTH, BEAM_NAP_M - 0.10, 1.0),
    "upper": Opening(WIDTH, A0 - 0.10 * WIDTH, BEAM_NAP_M + 0.10, 1.0),
    "gaps_high": Opening(WIDTH, A0, BEAM_NAP_M, 1.0, "high"),
    "gaps_mean": Opening(WIDTH, A0, BEAM_NAP_M, 1.0, "mean"),
    "gaps_low": Opening(WIDTH, A0, BEAM_NAP_M, 1.0, "low"),
}


class Parallel:
    """Keep native high-side area implicit. Update its ratio from prior surfaces only.

    This operator is valid for all gaps drowned. A dry sill invalidates the
    equivalent section. Stop instead of extrapolating the parallel closure.
    """

    def __init__(self, rule, opening):
        self.base = rule
        self.law = opening

    @property
    def closings(self):
        return self.base.closings

    def settings(self, t, node_z, levels, gate):
        params = self.base.settings(t, node_z, levels, gate)
        assert len(params) == 9 and params[0] == 1.0
        if not self.base.shut:
            a, b = sorted((node_z[gate.from_node], node_z[gate.to_node]))
            assert a > max(-A0 * SHARE / W)
            high = min(b, self.law.cap)
            low = min(a, self.law.cap)
            z = {"high": high, "mean": 0.5 * (low + high), "low": low}[self.law.head]
            areas = A0 * SHARE + W * z
            # Relative lagged pressure-area adjustment. The instantaneous native
            # pressure and end discharge remain shared in both directions.
            total = A0 + WIDTH * high
            assert min(areas) > 0 and total > 0
            params[5:7] = [float(v) for v in areas @ PHYSICAL / total]
        return params
