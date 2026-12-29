"""Calibrated parameters are not used. Test the entire registered candidate set."""

import json
from pathlib import Path

import numpy as np

from bearing import stamp
from compare import prior, stratified
from fetch import MO, SITES, ST
from gradient import avg, chord, read, solve, unpack

DIRECTIONS = {"flood": 1, "ebb": -1}


# Same event rules as bay_bed_observed_20261229/observed.py.
def crossing(t, y, cut=0.02):
    """Require stable sign for two samples on both sides of a direct crossing.

    Local magnitude confirmation can look farther than the immediate samples,
    but never across a gap or a direction change. Never interpolate an outage.
    """
    step = int(np.median(np.diff(t)))
    assert np.all(abs(np.diff(t) - step) <= 1)
    width = max(2, int(30 // step) + 1)
    all_events = {k: [] for k in DIRECTIONS}
    for key, sign in DIRECTIONS.items():
        x = sign * y
        for i in np.flatnonzero((x[:-1] < 0) & (x[1:] >= 0)):
            if i < 1 or i + 2 >= len(x):
                continue
            if not (x[i - 1] < 0 and x[i + 2] > 0):
                continue
            old = x[max(0, i - width + 1) : i + 1][::-1]
            new = x[i + 1 : i + width + 1]
            old = old[: np.cumprod(old < 0).sum()]
            new = new[: np.cumprod(new >= 0).sum()]
            if min(len(old), len(new)) < 2 or min(-old.min(), new.max()) < cut:
                continue
            q = t[i] + (t[i + 1] - t[i]) * (-x[i]) / (x[i + 1] - x[i])
            all_events[key].append(float(q))
    return all_events


def match(t, center, all_times):
    # Reject a window with two possible events of the same direction, and
    # any match spanning multiple reference events on the duplicate side.
    pairs = []
    for c in center:
        hits = [[d for d in times if abs(c - d) <= 90] for times in all_times]
        if any(len(found) != 1 for found in hits):
            continue
        chosen = [d[0] for d in hits]
        if any(sum(abs(u - d) <= 90 for u in center) != 1 for d in chosen):
            continue
        pairs.append([c, *chosen])
    return pairs


def budget(t, u, ec, h, jump, reservoir=True):
    energy = 0.0
    distance = 1.0
    steady = False
    # Lower-minus-mean horizontal momentum. With equal layer thickness
    # the pressure drive is a quarter of g H times the density slope.
    drag = 9.81 / 50**2
    drive = 0.25 * 9.81 * h * (0.00075 / 1500.0) * ec / distance
    delta = np.full_like(u, np.nan)
    previous, stirring = 0.0, 0.0
    for i in range(len(t)):
        if not (np.isfinite(u[i]) and np.isfinite(drive[i])):
            previous, stirring = 0.0, 0.0
            continue
        dt = 60 * (t[i] - t[i - 1]) if i else 0
        if not i or not np.isfinite(delta[i - 1]):
            stirring = np.sqrt(drag) * abs(u[i])
            energy = stirring**2
            dt = 0
        # The mixing speed decays over the turnover time of the old eddy.
        eq = np.sqrt(drag) * abs(u[i])
        stirring += (eq - stirring) * (-np.expm1(-dt * max(stirring, eq) / h))
        if reservoir:
            energy = (energy + dt * eq**3 / h) / (1 + dt * np.sqrt(energy) / h)
        else:
            energy = stirring**2
        rate = 8 * np.sqrt(energy) / (15 * h)
        # Test the exact fraction implied by implicit momentum damping.
        cost = 9.81 * h * max(0.0, jump[i]) * 0.00075 / 1500 / 8
        if cost > 0 and dt > 0:
            paid = min(energy, cost * dt * rate / (1 + dt * rate))
            reduction = paid / cost
            rate = reduction / (dt * (1 - reduction))
            energy -= paid
            assert energy >= 0 and reduction >= 0 and reduction < 1
        # With v=u+delta solve A*v + B*abs(v)*v = D exactly for fixed u.
        # The steady control drops only the shear tendency.
        if dt or steady:
            inv = 0.0 if steady else 1.0 / dt
            a, b = inv + rate, drag / h
            d = drive[i] + inv * previous + a * u[i]
            previous = 2 * d / max(1e-12, a + np.sqrt(a * a + 4 * b * abs(d))) - u[i]
        delta[i] = previous
    return delta


def timing(t, pair, models):
    ok = np.isfinite(pair).all(1)

    def detect(x):
        return [crossing(t, q) for q in x.T]

    obs = detect(pair)
    candidates = {k: detect(v) for k, v in models.items()}
    out = {}
    for name in DIRECTIONS:
        matches = []
        nobs = 0
        have = dict.fromkeys(models, 0)
        predicted = have.copy()
        for j in range(2):
            ref = obs[j][name]
            nobs += len(ref)

            def check(parts, ref=ref):
                rows = match(t, ref, parts)
                return [
                    r
                    for r in rows
                    if ok[
                        max(0, np.searchsorted(t, min(r)) - 1) : np.searchsorted(
                            t, max(r)
                        )
                        + 1
                    ].all()
                ]

            for k, x in candidates.items():
                have[k] += len(check([x[j][name]]))
                predicted[k] += len(x[j][name])
            matches.extend(check([x[j][name] for x in candidates.values()]))
        diff = np.array(matches)
        errors = {
            k: np.mean(abs(diff[:, i + 1] - diff[:, 0])) if matches else None
            for i, k in enumerate(models)
        }
        out[name] = {
            "observed": nobs,
            "matched": have,
            "predicted": predicted,
            "common": len(matches),
            "mae": errors,
        }
    return out


def assess(t, pair, outputs):
    valid = np.logical_and.reduce([np.isfinite(q) for q in outputs.values()])
    assert all(np.array_equal(valid, np.isfinite(q)) for q in outputs.values())
    u = np.where(valid, pair.mean(1), np.nan)
    pair = np.where(valid[:, None], pair, np.nan)
    half = (pair[:, 0] - pair[:, 1]) / 2
    estimates = {k: np.stack([u + v, u - v], axis=1) for k, v in outputs.items()}

    def opposition(z):
        return int(np.sum((z.min(1) <= -0.02) & (z.max(1) >= 0.02)))

    rows = []
    for sl in (slice(0, 1344), slice(1344, None)):
        n = int(valid[sl].sum())
        row = {"n": n}
        rows.append(row)
        if not n:
            continue
        row.update(
            rms={
                k: np.sqrt(np.nanmean((v[sl] - half[sl]) ** 2))
                for k, v in outputs.items()
            },
            opposite=dict(
                observed=opposition(pair[sl]),
                **{k: opposition(v[sl]) for k, v in estimates.items()},
            ),
            timing=timing(t[sl], pair[sl], {k: v[sl] for k, v in estimates.items()}),
        )
    return {"strong": all(r["n"] >= 0.8 * 1344 for r in rows), "halves": rows}


def test(m, s, t, regional, ec, profiles):
    pair = np.load(ST / (s + m + ".npy"))
    h = profiles[s][m]["sampled_m"]
    u = pair.mean(1)
    a, b = ("CM31", "TOL") if s == "TOL" else ("CM24", "CM31")

    def heading(site):
        angles = [r["full"]["heading"] for r in profiles[site].values() if "full" in r]
        assert np.ptp(angles) < 0.01
        return np.mean(angles)

    chord_heading, length = chord(a, b)
    angle = abs(np.radians(heading(a) - heading(b)))
    arc = length / np.sinc(angle / (2 * np.pi))
    error = abs((heading(a) + heading(b)) * 0.5 - chord_heading)
    out = {
        "chord_m": length,
        "arc_m": arc,
        "chord_heading": chord_heading,
        "arc_heading_mismatch": error,
    }
    west, east = ec[a][:, 0], ec[b][:, 0]
    lo = (avg(west) - avg(east))[192:] / length
    inst = (west - east)[192:] / length
    fast = np.convolve(west - east, np.ones(12) / 12, "valid")[181:] / arc
    early = (west - np.roll(east, 1))[192:] / length
    late = (west - np.roll(east, -1))[192:] / length
    late[-1] = np.nan
    slopes = {
        "regional": regional,
        "chord": lo,
        "arc": lo * length / arc,
        "instant": inst,
        "instant_arc": inst * length / arc,
        "quarter_arc": fast,
        "delay": early,
        "advance": late,
    }
    ok = np.isfinite(u) & np.logical_and.reduce(
        [np.isfinite(q) for q in slopes.values()]
    )
    methods = {
        k: solve(t, u, np.where(ok, q, np.nan), h, 1.0) for k, q in slopes.items()
    }
    out["path"] = assess(t, pair, methods)
    if s != "CM31":
        lower, upper = ec[s][192:].T
        jump = lower - upper
        small = 0.95 * lower - 1.05 * upper
        valid = np.isfinite(lo + regional + jump + u)
        v = np.where(valid, lo, np.nan)
        ref = solve(t, u, v, h, 1.0)
        np.testing.assert_allclose(budget(t, u, v, h, jump * 0, False), ref, atol=1e-12)
        solutions = {
            "regional": solve(t, u, np.where(valid, regional, np.nan), h, 1.0),
            "neutral": ref,
            "critical": stratified(t, u, v, h, 1.0, jump),
            "work": budget(t, u, v, h, jump),
            "refill": budget(t, u, v, h, jump, False),
            "offset": budget(t, u, v, h, small),
            "refill_offset": budget(t, u, v, h, small, False),
        }
        out["work"] = assess(t, pair, solutions)
    return out


def main():
    profiles, series, receipts = read("bearing"), read("sensors"), read("water")
    report = {}
    for m in MO:
        t = stamp(m + "-01") + np.arange(2688) * 15
        sea, _ = prior("MRZ", m, t)
        land, _ = prior("MAL", m, t)
        ec = {k: unpack(m, k, series, receipts)[0] for k in SITES}
        for s in SITES:
            if "full" in profiles[s][m]:
                report[m + "-" + s] = test(m, s, t, (sea - land) / 30000, ec, profiles)
    Path("alternatives.json").write_text(
        json.dumps(report, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    main()
