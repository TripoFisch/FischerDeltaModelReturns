"""Water the land takes from the channels and returns to them (#43, #124):
what the returned water carries, as blocks of their own.

A land unit (an island's farms, a managed wetland) joins the network at a
node. It takes water there (diversions, seepage), at the node's
concentration, and returns water there (drainage). Two laws for what the
returned water carries:

- `prescribed`: a given series, whatever the unit took in. DWR's Delta
  inputs give each drain a fixed seasonal cycle (ref:dwr2026dsm2input), as
  QUAL takes it. A managed wetland that diverts slough water at 10 mS/cm
  then returns it at about 1 (#43).
- `salt-balance`: the land returns the salt it takes. Rath, Hutton and Roy
  (2025, section 3.3, ref:rath2025salt) scale each drain's given salinity so
  that, over each six-month window, the salt returned equals the salt taken,
  by passes of the whole run. Here it is one pass, the run cut into
  six-month windows from its start: in each window a drain's given salinity
  is scaled by the ratio its unit reached in the window before (the salt it
  took over the salt its drain returned at the given salinity), and by 1 in
  the first. Scaling within the window itself feeds back at once (a drain
  saltier than its node makes the node saltier, which makes the drain
  saltier: seen to run away within days at the dead-end nodes, 29 Nov 2026),
  which their passes avoid by holding each pass's salinities fixed. Each
  node's unit is balanced on its own (they grouped five subregions). Both
  differences are assumptions, listed with the block.
"""

from __future__ import annotations

import numpy as np

WINDOW_S = 182.5 * 86_400  # six months, Rath et al.'s window (ref:rath2025salt, section 3.3)


class SaltBalance:
    """The `salt-balance` law for a set of land units, stepped with the network."""

    def __init__(self, units: int, dt: float) -> None:
        self.taken = np.zeros(units)  # salt taken in the window so far
        self.given = np.zeros(units)  # salt returned at the given salinity
        self.ratio = np.ones(units)  # the last whole window's ratio
        self.t = 0.0
        self.dt = dt
        self.ratios: list[np.ndarray] = []  # each window's, for the record

    def conc(self, given_conc: np.ndarray, taken_flow: np.ndarray, node_conc: np.ndarray,
             returned_flow: np.ndarray) -> np.ndarray:
        """This step's drain concentration per unit: flows in m3/s (taken and
        returned both positive), concentrations in the network's unit."""
        if self.t > 0 and int(self.t // WINDOW_S) != int((self.t - self.dt) // WINDOW_S):
            ok = (self.taken > 0) & (self.given > 0)
            self.ratio = np.where(ok, self.taken / np.where(ok, self.given, 1.0), 1.0)
            self.ratios.append(self.ratio.copy())
            self.taken[:] = 0.0
            self.given[:] = 0.0
        self.taken += np.maximum(taken_flow, 0.0) * node_conc * self.dt
        self.given += np.maximum(returned_flow, 0.0) * given_conc * self.dt
        self.t += self.dt
        return given_conc * self.ratio
