"""Excess-sediment routing outside a single stage boundary. All ledger mass in kg."""

from collections import deque

import numpy as np

MODES = {
    "through": 0.0,
    "mixed": 1.0,
    "parcels": 1.0,
    "shorter": 0.5,
    "longer": 2.0,
    "occupied": 1.0,
}
STEP = 300


class Parcels:
    """Left edge faces the sea. Positive volume moves right, negative volume left."""

    def __init__(self, volume, initial):
        self.volume = volume
        self.cells = deque([(volume, initial)])

    def exchange(self, volume, inlet):
        if volume == 0:
            return 0.0
        if volume > 0:
            self.cells.appendleft((volume, inlet))
            pop, put = self.cells.pop, self.cells.append
        else:
            self.cells.append((-volume, inlet))
            pop, put = self.cells.popleft, self.cells.appendleft
        left = abs(volume)
        out = 0.0
        while left > 0:
            size, c = pop()
            take = min(size, left)
            out += take * c / 1000.0
            left -= take
            if size > take:
                put((size - take, c))
        return out

    def inventory(self):
        if not np.isclose(sum(v for v, _ in self.cells), self.volume, rtol=1e-11):
            raise ValueError("Lost capacity")
        return sum(v * c for v, c in self.cells) / 1000.0


class Mixed:
    """Continuous stirred reservoir with equal incoming and outgoing flow."""

    def __init__(self, volume, initial):
        self.volume = volume
        self.c = initial

    def exchange(self, volume, inlet):
        x = abs(volume) / self.volume
        if not x:
            return 0.0
        gain = -np.expm1(-x)
        # Time mean of the exit concentration. Avoid subtracting two
        # nearly equal concentrations when the turnover fraction is tiny.
        w = gain / x
        out = (w * self.c + (1 - w) * inlet) * abs(volume) / 1000
        self.c += gain * (inlet - self.c)
        return out

    def inventory(self):
        return self.volume * self.c / 1000


def route(mode, volume, initial, flow, profile):
    """Only the positive lower excess can pause, background travels immediately."""
    if (
        volume <= 0
        or not np.isfinite(volume)
        or initial < 0
        or not np.isfinite(initial)
        or not np.isfinite(flow).all()
        or profile.shape != (len(flow), 2)
        or not np.isfinite(profile).all()
        or np.min(profile) < 0
    ):
        raise ValueError("Invalid two-level input")
    cap = volume * MODES[mode]
    starting = initial if mode == "occupied" else 0.0
    store = (Mixed if mode == "mixed" else Parcels)(cap, starting) if cap > 0 else None
    mean = profile.mean(axis=1)
    candidate = mean.copy()
    excess = np.maximum(profile[:, 1] - profile[:, 0], 0)
    amount = flow.astype(float) * STEP
    inbound = np.maximum(amount, 0)
    raw = inbound * mean / 1000
    feed = inbound * excess / 2000
    returned = np.zeros(len(flow))
    released = np.zeros(len(flow))
    held = np.zeros(len(flow) + 1)
    held[0] = cap * starting / 1000.0
    for i, delta in enumerate(amount):
        if store is None:
            released[i] = feed[i]
            continue
        out = store.exchange(delta / 2, excess[i] if delta > 0 else 0.0)
        if delta > 0:
            released[i] = out
            candidate[i] = (raw[i] - feed[i] + out) * 1000.0 / delta
        elif delta < 0:
            returned[i] = out
        held[i + 1] = store.inventory()
    delivered = inbound * candidate / 1000.0
    error = held[:-1] + raw - delivered - returned - held[1:]
    if not np.all(np.isfinite(candidate)) or min(candidate) < 0 or min(held) < 0:
        raise ValueError("Invalid routed concentration or inventory")
    if np.sum(abs(error)) > 1e-10 * max(1.0, held[0] + raw.sum()):
        raise ValueError("Anomalous mass loss")
    cumulative = np.cumsum(error)
    nonzero = np.sign(flow[flow != 0])
    log = {
        "capacity_m3": cap,
        "largest_stock_kg": held.max(),
        "abs_step_residual_kg": abs(error).sum(),
        "max_cumulative_residual_kg": abs(cumulative).max(),
        "reversals": int(np.count_nonzero(nonzero[1:] != nonzero[:-1])),
    }

    def segment(a, b):
        return {
            "initial_kg": held[a],
            "gross_sea_in_kg": raw[a:b].sum(),
            "held_feed_kg": feed[a:b].sum(),
            "released_inland_kg": released[a:b].sum(),
            "delivered_kg": delivered[a:b].sum(),
            "returned_kg": returned[a:b].sum(),
            "final_kg": held[b],
            "flood_m3": inbound[a:b].sum(),
            "ebb_m3": -np.minimum(amount[a:b], 0).sum(),
        }

    half_week = 7 * 86400 // (2 * STEP)
    log["periods"] = [
        segment(i, min(i + half_week, len(flow)))
        for i in range(0, len(flow), half_week)
    ]
    log["full"] = segment(0, len(flow))
    return candidate, log
