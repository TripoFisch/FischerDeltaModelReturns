"""Bounds on visible fractions of an impounded bank. No channel or release state."""

from dataclasses import dataclass, asdict
import math


@dataclass(frozen=True)
class Forcing:
    day: int
    crest: float | None
    rain: float | None
    pan: float | None
    thermal: float | None


@dataclass
class Ledger:
    """Water volumes in metres per square metre of potential pocket area."""

    cap: float
    initial: float
    end: float
    rain: float = 0.0
    river: float = 0.0
    overflow: float = 0.0
    loss: float = 0.0

    @property
    def fraction(self):
        return math.sqrt(self.end / self.cap)

    def check(self):
        if not all(math.isfinite(v) and v >= -1.0e-13 for v in asdict(self).values()):
            raise ArithmeticError("Nonphysical store")
        balance = (
            self.initial + self.rain + self.river - self.overflow - self.loss - self.end
        )
        if abs(balance) > 1.0e-11 or self.end > self.cap + 1.0e-13:
            raise ArithmeticError("Unbalanced store")
        return balance

    def add_rain(self, volume):
        self.rain += volume
        excess = max(0.0, volume + self.end - self.cap)
        self.overflow += excess
        self.end = min(self.cap, volume + self.end)
        self.check()

    def top_up(self, head):
        wanted = min(1.0, max(0.0, head / (2.0 * self.cap)))
        amount = max(0.0, self.cap * wanted * wanted - self.end)
        self.river += amount
        self.end += amount
        self.check()

    def change(self, depth=0.0, exponential=None):
        before = self.end
        if exponential is None:
            # Removing depth over the currently wet area integrates dV=A(h) dh.
            new_fraction = max(0.0, self.fraction - depth / (2.0 * self.cap))
            self.end = self.cap * new_fraction * new_fraction
        else:
            self.end *= exponential
        self.loss += max(0.0, before - self.end)
        self.check()


def envelope(history, depth, threshold, mode):
    if (
        not math.isfinite(depth)
        or depth <= 0
        or not math.isfinite(threshold)
        or not history
    ):
        raise ValueError("Positive depth and real threshold required")
    if mode not in ("rain", "pan", "thermal", "gravity", "linear", "closed", "instant"):
        raise ValueError("Unknown drawdown")
    capa = depth / 2.0

    def reset():
        return [Ledger(capa, v, v) for v in (0.0, capa)]

    bounds = reset()
    previous = None
    start = history[0].day
    unknown = 0
    for x in history:
        if previous is not None and x.day != previous + 1:
            raise ValueError("Nonconsecutive forcing")
        previous = x.day
        for value in (x.rain, x.pan, x.thermal):
            if value is not None and (not math.isfinite(value) or value < 0):
                raise ValueError("Negative weather")
        if x.crest is not None and not math.isfinite(x.crest):
            raise ValueError("Invalid crest")
        dry = x.thermal if mode == "thermal" else x.pan
        met = mode in ("rain", "thermal", "pan")
        forced = x.crest is not None and mode != "rain" and x.crest >= threshold + depth
        if (mode != "rain" and x.crest is None) or (
            met and (x.rain is None or dry is None)
        ):
            # Start a new closed ledger rather than invent a flux across a gap.
            bounds = reset()
            unknown += 1
            start = x.day + 1
            if forced:
                for store in bounds:
                    store.top_up(depth)
                start = x.day
            continue
        for store in bounds:
            if met:
                store.add_rain(x.rain)
                store.change(dry)
            elif x.crest <= threshold:
                if mode == "instant":
                    store.change(depth)
                elif mode == "linear":
                    store.change(exponential=math.exp(-1.0 / 14.0))
                elif mode == "gravity":
                    store.change(depth / 14.0)
            if mode != "rain":
                store.top_up(x.crest - threshold)
        if bounds[0].end > bounds[1].end + 1.0e-13:
            raise ArithmeticError("Crossed uncertainty interval")
    lower, upper = (s.fraction for s in bounds)
    return dict(
        lower=lower,
        upper=upper,
        resolved=abs(upper - lower) < 1.0e-9,
        initial_unknown=True,
        unknown=unknown,
        last_span=max(0, previous - start + 1),
        budget=[asdict(s) | dict(residual=s.check()) for s in bounds],
    )


def checks():
    def day(i, h, r=0.0, e=0.0):
        return Forcing(i, h, r, e, None)

    def model(forcing, rule="pan"):
        return envelope(forcing, 0.12, 1.0, rule)

    assert abs(model([day(1, 1.2), day(2, 0.0, 0.0, 0.03)])["lower"] - 0.75) < 1.0e-12
    assert model([day(1, 1.2), day(2, 0.0, 0.0, 0.15)])["upper"] == 0.0
    assert model([day(1, 1.2), day(2, 0.0)], "instant")["upper"] == 0.0
    initial = model([day(1, 1.2), day(2, 1.2)])["budget"][0]
    assert abs(initial["river"] - 0.06) < 1.0e-12 and initial["end"] == initial["river"]
    assert (
        abs(
            sum(initial["river"] * a for a in (7.0, 30.0, 63.0))
            - 100.0 * initial["end"]
        )
        < 1.0e-10
    )
    half = model([day(1, 1.2)] + [day(i, 0.0) for i in range(2, 9)], "gravity")
    assert abs(half["lower"] - 0.5) < 1.0e-12
    linear = model([day(1, 1.2)] + [day(i, 0.0) for i in range(2, 16)], "linear")
    assert abs(linear["lower"] ** 2 - math.exp(-1.0)) < 1.0e-12
    assert not model([day(1, 1.2), day(2, None)])["resolved"]
    assert model([day(1, None), day(2, 1.2)])["resolved"]
    assert not model([day(1, 0.0)])["resolved"]
    assert (
        abs(model([day(1, 1.0, 0.1)], "rain")["budget"][0]["overflow"] - 0.04) < 1.0e-12
    )
    for v in (
        [day(1, 0.0), day(1, 0.0)],
        [day(1, 0.0), day(3, 0.0)],
        [day(1, 0.0, -0.1)],
    ):
        try:
            model(v)
        except ValueError:
            continue
        raise AssertionError("Missing rejection")
    return dict(
        balance=True,
        area_split=True,
        censored=True,
        clock=True,
        closed=True,
        dry=True,
        repeated=True,
        linear=True,
        gravity=True,
    )
