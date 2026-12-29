"""Temperature and missing power inferred only from the preceding 14 days."""

from functools import lru_cache

import numpy as np

from memory_sources import CALENDAR, GOLD, controls, heat, previous, reservoir, setup

C = heat.CAPACITY * 2.0
G = heat.G
K = G * 3600.0 / C
R = heat.RATE
S = 3600.0 / C
HEAT = (
    "launch",
    "first_three",
    "whole",
    "anchor",
    "launch_gate",
    "three_gate",
    "whole_gate",
)
POWER = (
    "storage",
    "raw_power",
    "shrink",
    "decay",
    "prior_mean",
    "last_8",
    "storage_gate",
)
ASSIM = (
    "analyse",
    "fast_decay",
    "persistent",
    "precise",
    "rough",
    "analyse_gate",
    "analysed_source",
)
EXTENDED = (*POWER, *ASSIM)
NEW = (*HEAT, *EXTENDED)
HOURS = heat.MID


def rounding(x):
    return round(float(x), 10)


def closure(equilibrium, water, rate):
    # Half-day contribution from each of the two endpoint days.
    dt = (len(water) - 1) * 86400.0

    def average(arr):
        return (arr.sum() - 0.5 * (arr[0] + arr[-1])) / (len(arr) - 1)

    air = G * average(equilibrium - water)
    source = -C * rate / 3600.0 * average(water)
    storage = (water[-1] - water[0]) * C / dt
    return float(storage - air - source)


def prior_water(train, hist, day):
    kernel = heat.trial.features(hist, heat.trial.COMBINED)
    beta = heat.trial.fit(train, kernel)
    tides_removed = (train - kernel @ beta).reshape(14, day)
    valid = np.isfinite(tides_removed).sum(1)
    assert min(valid) >= 0.5 * day
    return np.nanmedian(tides_removed, axis=1), valid.tolist()


def daily(date, site, stress):
    sample = heat.trial.air(CALENDAR[date], site, stress)
    air = sample.reshape(14, 96).mean(axis=1)
    return air + (0.5 * heat.light(date, setup.COORDS[site][1]) - 100.0) / G


@lru_cache(maxsize=128)
def evolve(rate, horizon):
    # Exact 12-hour centred state step. Power is a first-order decaying
    # anomaly. Add independent process-noise innovations at each half day.
    inv = 0.0 if horizon is None else 1.0 / horizon
    total = K + rate
    p, q = np.exp([-12 * total, -12 * inv])
    coupling = S * (q - p) / (total - inv) if abs(total - inv) > 1.0e-10 else S * 12 * p
    matrix = np.array([[p, coupling], [0.0, q]])
    shift = K * (1.0 - p) / total
    noise = np.diag([0.5**2 / 2, 50.0**2 * (1.0 - q * q)])
    return matrix, float(shift), noise


def filter_water(eq, water, rate, horizon, width):
    matrix, scalar, noise = evolve(rate, horizon)
    state = np.zeros(2)
    p = np.diag([1.0, 50.0**2])
    errors = []
    min_eigen = 1.0e9
    max_diff = 0.0

    def advance(x, p, field):
        return matrix @ x + np.array(
            [scalar * field, 0.0]
        ), matrix @ p @ matrix.T + noise

    for flux, y in zip(eq, water, strict=True):
        state, p = advance(state, p, flux)
        innovation = y - state[0]
        gain = p[:, 0] / (p[0, 0] + width**2)
        state = state + gain * innovation
        conv = np.eye(2)
        conv[:, 0] -= gain
        p = conv @ p @ conv.T + width**2 * np.outer(gain, gain)
        errors.append(rounding(innovation))
        state, p = advance(state, p, flux)
        max_diff = max(max_diff, float(abs(p[0, 1] - p[1, 0])))
        min_eigen = min(min_eigen, float(np.linalg.eigvalsh(p)[0]))
    assert max_diff < 1.0e-10 and min_eigen >= -1.0e-12
    return state, {
        "T_prime_C": rounding(state[0]),
        "power_W_m2": rounding(state[1]),
        "covariance": p.tolist(),
        "innovations_C": errors,
        "min_eigen": min_eigen,
        "max_asymmetry": max_diff,
    }


def forecast(date, site, history, stress, day):
    train, hist, query = history
    assert hist.max() < 0 and query.min() >= 0 and query.max() < 336
    earlier = previous(date)
    ref, raw = reservoir.estimates(
        date, site, history, CALENDAR[date], stress, day, GOLD[site]
    )
    y = {name: ref[name] for name in controls}
    base = raw["models"]["admit"]
    assert abs(base["max_error_C"]) < 1.0e-8
    # The local harmonic intercept differs from the arithmetic mean.
    beta = heat.trial.fit(train, heat.trial.features(hist, heat.trial.COMBINED))
    mean = float(beta[0])
    tide = ref["mixed"] - mean
    residual = train - heat.trial.features(hist, heat.trial.COMBINED) @ beta
    start = mean + float(np.nanmean(residual[-day:]))
    assert (
        abs(
            ref["mixed_relax"] - ref["mixed"] - (start - mean) * np.exp(-query / 48.0)
        ).max()
        < 1.0e-9
    )
    incoming = mean + (start - mean) * np.exp(-HOURS / 168.0)
    equilibrium = daily(date, site, stress)
    u = np.repeat(equilibrium, 96)
    gate = R + GOLD[site]["rates_per_hour"]["ocean"]
    book = {"prior": earlier, "launch_C": start, "background_C": mean, "budget": {}}

    def fit(key, watts, rate=R, initial=start, outer=incoming):
        x, check = heat.single(initial, u + watts / G, K, query, outer, rate)
        assert np.isfinite(x).all() and abs(check["max_error_C"]) < 1.0e-8
        y[key] = tide + x
        book["budget"][key] = check
        return x

    first = (start - equilibrium[0]) * G
    three = (start - np.mean(equilibrium[:3])) * G
    whole = (mean - np.mean(equilibrium)) * G
    book["references_W_m2"] = [first, three, whole]
    fit("launch", first)
    fit("first_three", three)
    fit("whole", whole)
    fit("anchor", first, outer=start)
    fit("launch_gate", first, gate)
    fit("three_gate", three, gate)
    fit("whole_gate", whole, gate)
    if earlier:
        e = daily(earlier, site, stress) - mean
        water, n = prior_water(train, hist, day)
        unbounded = closure(e, water, R)
        bounded = np.clip(unbounded, -150.0, 150.0)
        power = {
            "storage": bounded,
            "raw_power": unbounded,
            "shrink": bounded * 13 / 20,
            "decay": bounded,
            "prior_mean": -e.mean() * G,
            "last_8": np.clip(closure(e[-8:], water[-8:], R), -150.0, 150.0),
            "storage_gate": np.clip(closure(e, water, gate), -150.0, 150.0),
        }
        book.update(
            prior_equilibrium_C=e.tolist(),
            prior_temperature_anomaly_C=water.tolist(),
            power_W_m2=power,
            prior_daily_n=n,
        )
        for name, w in power.items():
            fit(
                name,
                w * np.exp(-HOURS / 168.0) if name == "decay" else w,
                gate if name == "storage_gate" else R,
            )
        book["posterior"] = {}
        for name in ASSIM:
            rate = gate if name == "analyse_gate" else R
            memory = {"fast_decay": 72.0, "persistent": None}.get(name, 168.0)
            noise = {"precise": 0.125, "rough": 0.5}.get(name, 0.25)
            state, meta = filter_water(e, water, rate, memory, noise)
            book["posterior"][name] = meta
            emitted = state[1] * (np.exp(-HOURS / memory) if memory else 1.0)
            outer = (
                mean + state[0] * np.exp(-HOURS / 168.0)
                if name == "analysed_source"
                else incoming
            )
            fit(name, emitted, rate, mean + state[0], outer)
    assert set(y) == set(controls + HEAT + (EXTENDED if earlier else ()))
    return y, book


def checks():
    errors = []
    for origin in (-5.0, 0.0, 18.0, 30.0):
        for mode in (-85.0, 0.0, 85.0):
            eq = np.full(14, origin - mode / G) - origin
            water = np.zeros_like(eq)
            power = closure(eq, water, R)
            errors.append(abs(power - mode))
            for h in (None, 72.0, 168.0):
                state, _meta = filter_water(eq, water, R, h, 0.25)
                if mode:
                    assert state[1] * mode > 0
                else:
                    assert abs(state).max() < 1.0e-10
    assert max(errors) < 1.0e-10
    # A linear heat trend should retain the correct storage power. Explicitly
    # omit exchange and set equilibrium equal to the changing water target.
    ramp = np.linspace(0.0, 1.0, 14)
    storage = closure(ramp, ramp, 0.0)
    assert abs(storage - C / (86400.0 * 13)) < 1.0e-10
    return {
        "synthetic_cases": len(errors),
        "max_W_m2_error": max(errors),
        "ramp_W_m2": storage,
    }
