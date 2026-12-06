"""Research coupling to finite storage columns, not Bay/coastal momentum models.

Each native port owns one integrated water/salt/dye transfer. The adjacent
column receives the exact opposite amount. Iteration changes boundary guesses,
never these accepted transfers; exhaustion restores the native state and fails.
Columns are rectangular, isothermal, wet storage test doubles with moving
interfaces, no lateral dynamics and no momentum or heat budget.
"""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json

import numpy as np


@dataclass
class Column:
    area_m2: float
    bed_m: float
    inventory: np.ndarray  # layer x (water m3, salt psu*m3, dye kg)

    def __post_init__(self):
        self.inventory = np.array(self.inventory, dtype=float, copy=True)
        if not np.isfinite([self.area_m2, self.bed_m]).all() or self.area_m2 <= 0:
            raise ValueError("finite positive area and finite bed required")
        a = self.inventory
        if a.ndim != 2 or a.shape[1] != 3 or a.shape[0] < 1 or not np.isfinite(a).all():
            raise ValueError("finite layer x three inventory required")
        if np.any(a[:, 0] <= 0) or np.any(a[:, 1:] < 0):
            raise ValueError("finite columns require wet layers and nonnegative inventories")

    def fork(self):
        return Column(self.area_m2, self.bed_m, self.inventory)

    def levels(self):
        v = self.inventory[:, 0]
        surface = self.bed_m + v.sum() / self.area_m2
        return np.r_[surface, surface - np.cumsum(v) / self.area_m2]

    def boundary(self):
        z = self.levels()
        return ("level", float(z[0]), z[1:-1].tolist(),
                (self.inventory[:, 1] / self.inventory[:, 0]).tolist())

    def dye(self):
        return self.inventory[:, 2] / self.inventory[:, 0]

    def changed(self, increments):
        return Column(self.area_m2, self.bed_m, self.inventory + increments)


class CouplingFailure(RuntimeError):
    """A step is rejected with all owners left at the accepted starting state."""


class CoupledColumns:
    """A native Layered block with one finite column for every port.

    Index identity is intentional: these synthetic columns and Gate layers
    share initial interfaces and layer identities. Their evolving interfaces
    need not coincide. This is not a conservative remapper for unrelated meshes.
    External signed amounts are frozen before iteration and must explicitly
    include the salt/dye carried by supplied or withdrawn water.
    """

    def __init__(self, block, columns, *, port_ids, tol, max_iter=40, relax=0.7, time_s=0.0):
        self.block = block
        self.columns = [c.fork() for c in columns]
        self.port_ids = tuple(port_ids)
        if self.port_ids != tuple(range(len(self.columns))) or not self.columns:
            raise ValueError("every port must have exactly one owner in native port order")
        self.layers = self.columns[0].inventory.shape[0]
        if any(c.inventory.shape != (self.layers, 3) for c in self.columns):
            raise ValueError("columns must use the same number of layers")
        if set(tol) != {"level_m", "interface_m", "salinity_psu", "dye_kgm3"}:
            raise ValueError("all four boundary-state tolerances are required")
        self.tol = dict(tol)
        self.limits = np.array([tol[k] for k in ("level_m", "interface_m", "salinity_psu", "dye_kgm3")])
        if not np.isfinite(self.limits).all() or np.any(self.limits <= 0):
            raise ValueError("finite positive tolerances required")
        if not isinstance(max_iter, int) or max_iter < 1 or not 0 < relax <= 1:
            raise ValueError("positive iteration count and relaxation in (0,1] required")
        if not np.isfinite([relax, time_s]).all():
            raise ValueError("finite relaxation and clock required")
        self.max_iter, self.relax, self.time_s = max_iter, relax, float(time_s)

    def fork(self):
        """In-memory checkpoint, including native face momentum and tracer.

        No disk serialization or cross-version restart is implemented here.
        """
        return CoupledColumns(self.block.fork(), self.columns, port_ids=self.port_ids,
                              tol=self.tol, max_iter=self.max_iter, relax=self.relax,
                              time_s=self.time_s)

    def state_hash(self):
        # Public state witness. Native fork/save also retain its private hints.
        state = {"time_s": self.time_s, "columns": [c.inventory.tolist() for c in self.columns],
                 "area": self.block.areas(), "levels": self.block.levels(),
                 "salt": self.block.salt_mass(), "dye": self.block.tracer_mass(),
                 "velocity": self.block.velocities(), "flow": self.block.flows()}
        return hashlib.sha256(json.dumps(state, sort_keys=True, allow_nan=False).encode()).hexdigest()

    @staticmethod
    def residual(candidate, guess):
        result = np.zeros(4)
        for a, b in zip(candidate, guess, strict=True):
            za, zb = a.levels(), b.levels()
            result[0] = max(result[0], abs(za[0] - zb[0]))
            result[1] = max(result[1], np.max(np.abs(za[1:-1] - zb[1:-1]), initial=0.0))
            for k in (1, 2):
                ca = a.inventory[:, k] / a.inventory[:, 0]
                cb = b.inventory[:, k] / b.inventory[:, 0]
                result[k + 1] = max(result[k + 1], np.max(np.abs(ca - cb)))
        return result

    def native_totals(self):
        """Refuse nonfinite or negative native state, including dry-cell mass."""
        for name in ("areas", "salt_mass", "tracer_mass", "velocities", "flows"):
            value = np.asarray(getattr(self.block, name)(), dtype=float)
            if value.ndim != 2 or value.shape[1] != self.layers or not np.isfinite(value).all():
                raise CouplingFailure(f"invalid native {name}")
            if name in ("areas", "salt_mass", "tracer_mass") and np.any(value < 0):
                raise CouplingFailure(f"negative native {name}")
        totals = np.array([*self.block.totals(), np.sum(self.block.tracer_mass())])
        if totals.shape != (3,) or not np.isfinite(totals).all() or np.any(totals < 0):
            raise CouplingFailure("invalid native totals")
        return totals

    def step(self, dt, external, *, start_s=None, wind0=(0.0, 0.0), wind1=(0.0, 0.0)):
        """Advance once or restore and reject. No residual carry or time-step retry.

        Infeasible scalar candidates may retract only their endpoint guesses
        to zero before reevaluation. Actual transfers and accepted inventories
        are never clipped. Retractions share the original iteration budget.
        """
        if not np.isfinite(dt) or dt <= 0:
            raise ValueError("finite positive exchange step required")
        if start_s is not None and start_s != self.time_s:
            raise ValueError("exchange start must equal the accepted clock")
        ext = np.asarray(external, dtype=float)
        if ext.shape != (len(self.columns), self.layers, 3) or not np.isfinite(ext).all():
            raise ValueError("finite external port x layer x three amounts required")
        if np.asarray([wind0, wind1]).shape != (2, 2) or not np.isfinite([wind0, wind1]).all():
            raise ValueError("finite EN wind endpoints required")
        initial = self.columns
        # This also refuses unsupported dry or exhausted external columns.
        guess = [c.changed(e) for c, e in zip(initial, ext, strict=True)]
        start = [c.boundary() for c in initial]
        start_dye = [c.dye().tolist() for c in initial]
        before = self.native_totals()
        previous_time = self.time_s
        committed = False
        safeguards = []
        residual = np.full(4, np.inf)
        self.block.save()
        try:
            for iteration in range(1, self.max_iter + 1):
                self.block.restore()
                substeps, unstable, totals, layer_totals = self.block.advance_transport(
                    dt, start, [c.boundary() for c in guess], wind0, wind1,
                    start_dye, [c.dye().tolist() for c in guess])
                if not isinstance(substeps, int) or substeps <= 0:
                    raise CouplingFailure("positive integer native substeps required")
                ports = np.asarray(layer_totals, dtype=float)
                section = np.asarray(totals, dtype=float)
                if ports.shape != (len(initial), self.layers, 6) or not np.isfinite(ports).all() or np.any(ports < 0):
                    raise CouplingFailure("invalid native integrated transfers")
                if section.shape != (len(initial), 6) or not np.allclose(ports.sum(axis=1), section, rtol=1e-12, atol=1e-8):
                    raise CouplingFailure("layer and section transfers disagree")
                # Native in/out refer to the block. Columns take the opposite.
                into_columns = ports[:, :, 1::2] - ports[:, :, 0::2]
                after = self.native_totals()
                expected = -into_columns.sum(axis=(0, 1))
                gross = ports.sum(axis=(0, 1)).reshape(3, 2).sum(axis=1)
                scale = np.maximum.reduce([np.abs(before), np.abs(after), gross])
                if np.any(np.abs(after - before - expected) > 1e-7 + 1e-10 * scale):
                    raise CouplingFailure("native block inventory does not close against its ports")
                raw = [c.inventory + (e + x) for c, e, x in zip(initial, ext, into_columns, strict=True)]
                if any(not np.isfinite(a).all() or np.any(a[:, 0] <= 0) for a in raw):
                    raise CouplingFailure("nonfinite or exhausted candidate water inventory")
                negative = [a[:, 1:] < 0 for a in raw]
                if any(mask.any() for mask in negative):
                    retracted = []
                    changed_guess = False
                    for port, (g, a, mask) in enumerate(zip(guess, raw, negative, strict=True)):
                        inventory = g.inventory.copy()
                        for layer, scalar in np.argwhere(mask):
                            component = int(scalar) + 1
                            previous = float(inventory[layer, component])
                            safeguards.append({"iteration": iteration, "port": port, "layer": int(layer),
                                               "component": component, "candidate": float(a[layer, component]),
                                               "previous_guess": previous, "new_guess": 0.0})
                            changed_guess |= previous != 0.0
                            inventory[layer, component] = 0.0
                        retracted.append(Column(g.area_m2, g.bed_m, inventory))
                    if not changed_guess:
                        raise CouplingFailure("negative scalar candidate with no feasible guess retraction")
                    guess = retracted
                    continue
                candidate = [Column(c.area_m2, c.bed_m, a) for c, a in zip(initial, raw, strict=True)]
                residual = self.residual(candidate, guess)
                if np.all(residual <= self.limits):
                    report = {"port_amounts": ports, "external_amounts": ext.copy(),
                              "coupling_residual": residual, "iterations": iteration,
                              "substeps": substeps, "unstable": unstable, "safeguards": safeguards,
                              # Count changed scalar endpoint components, not iterations.
                              "guess_retractions": sum(s["previous_guess"] != s["new_guess"] for s in safeguards)}
                    self.columns = candidate
                    self.time_s += dt
                    committed = True
                    return report
                guess = [Column(a.area_m2, a.bed_m,
                                (1 - self.relax) * a.inventory + self.relax * b.inventory)
                         for a, b in zip(guess, candidate, strict=True)]
            raise CouplingFailure(f"boundary states did not converge in {self.max_iter} iterations; residual={residual.tolist()}")
        finally:
            # Includes PyO3 PanicException and interruption (BaseException).
            if not committed:
                self.block.restore()
                self.columns = initial
                self.time_s = previous_time
