"""How much can reporting and section uncertainty change a current reversal?"""

import sys
from pathlib import Path

import numpy as np
from offset import shift
from timing import HERE as GAUGE
from timing import KEYS, get_input, load, masks, record, velocity

OMEGA = 2 * np.pi / 745.0
FT = 0.3048


def basis(t, model):
    """Demean on paired timestamps, rotate modeled phase onto the real axis."""
    a = np.exp(-1j * OMEGA * t / 60.0)
    a = (a - a.mean()) * 2.0 / len(a)
    z = a @ model
    assert abs(z) > 1.0e-7
    return a * np.conj(z) / abs(z)


def interval(coeff, low, high):
    assert np.all(low <= high)
    p = coeff * low
    q = coeff * high
    return float(np.minimum(p, q).sum()), float(np.maximum(p, q).sum())


def phase_limit(c, low, high):
    # Box in the rotated complex plane contains every reachable harmonic.
    left, right = interval(c.real, low, high)
    bot, top = interval(c.imag, low, high)
    gap = max(bot, -top, 0.0)
    return {
        "real": [left, right],
        "imaginary": [bot, top],
        "minimum_minutes": float(np.arctan2(gap, max(0.0, right)) / OMEGA),
        "cannot_match": bool(gap > 1.0e-10 or right <= 0.0),
    }


def delay(c, x):
    return float(-np.angle(c @ x) / OMEGA)


def direction_loss(model, lo, hi):
    impossible = (
        ((model > 0) & (hi <= 0)) | ((model < 0) & (lo >= 0)) | ((model == 0) & ((lo > 0) | (hi < 0)))
    )
    return int(impossible.sum())


def uniform(model, v, radius):
    """Exact best sign count under a single meter zero shift, including endpoints."""
    critical = np.unique(np.r_[-radius, 0.0, radius, -v[abs(v) <= radius]])
    tests = np.r_[critical, (critical[1:] + critical[:-1]) * 0.5]
    return min(int(np.count_nonzero(np.sign(v + b) != np.sign(model))) for b in tests)


def threshold(model, v):
    wrong = np.sign(model) != np.sign(v)
    required = max(0, int(wrong.sum()) - len(v) // 10)
    return float(np.sort(abs(v[wrong]))[required - 1]) if required else 0.0


def quantum(v):
    """Coarsest observed decimal lattice, not an accuracy claim."""
    for decimals in range(7):
        a = v / FT * 10**decimals
        if np.max(abs(a - np.rint(a))) < 1.0e-7:
            ticks = np.unique(np.rint(a).astype(int))
            if len(ticks) >= 4 and np.min(np.diff(ticks)) == 1:
                return FT / 10**decimals
    return None


def velocity_row(t, m, v, increment, full):
    sizes = {"centimetre": 0.01, "three": 0.03, "five": 0.05}
    if increment is not None:
        sizes["half_tick"] = increment / 2
    r = {
        "n": len(v),
        "wrong": int((np.sign(m) != np.sign(v)).sum()),
        "needed_90": threshold(m, v),
        "stress": {},
    }
    if full:
        c = basis(t, m)
        r.update(delay_minutes=delay(c, v), necessary=float(abs(c.imag @ v) / np.sum(abs(c.imag))))
    for name, delta in sizes.items():
        item = r["stress"][name] = {
            "radius": delta,
            "independent": direction_loss(m, v - delta, v + delta),
            "uniform": uniform(m, v, delta),
        }
        if full:
            item["phase"] = phase_limit(c, v - delta, v + delta)
    return r


def factors(z, v, z_alt, fit):
    b0, b1, b2, b3 = fit["full"]
    s0, s1 = fit["speed"]
    models = {"speed": (s0 + s1 * v, np.full_like(v, s1)), "constant": (b0 + b1 * v, np.full_like(v, b1))}
    for origin, level in (("nominal", z), ("conditional", z_alt)):
        for label, scale in (("half", 0.5), ("one", 1.0), ("double", 2.0)):
            h = (level - fit["ref"]) * scale
            area = b1 + b3 * h
            models[origin + "_" + label] = (b0 + b2 * h + area * v, area)
    assert all(np.min(area) > 0 for _, area in models.values())
    return models


def section_row(t, model, v, q, z, alt, fit, full):
    runs = factors(z, v, alt, fit)
    if full:
        c = basis(t, model)
    gross = float(abs(model).mean())
    r = {"n": len(v), "sim_abs": gross, "scenarios": {}, "limits": {}}
    for name, (values, areas) in {"reported": (q, None), **runs}.items():
        item = r["scenarios"][name] = {
            "wrong": int((np.sign(values) != np.sign(model)).sum()),
            "observed_abs": float(abs(values).mean()),
            "departure_from_gauge": float(np.sqrt(np.mean((values - q) ** 2))),
            "error_vs_model": float(np.sqrt(np.mean((values - model) ** 2))),
        }
        if areas is not None:
            item.update(min_area=float(areas.min()), max_area=float(areas.max()))
        if full:
            item["delay_minutes"] = delay(c, values)
    for key, uncertainty in (("area", 0.0), ("joint", 0.03)):
        # Keep the reported value as an additional admissible comparison.
        low = np.min([q, *[value - area * uncertainty for value, area in runs.values()]], axis=0)
        high = np.max([q, *[value + area * uncertainty for value, area in runs.values()]], axis=0)
        possible = float(np.maximum(abs(low), abs(high)).mean())
        minimum = float(np.maximum(np.maximum(low, -high), 0).mean())
        item = r["limits"][key] = {
            "min_abs": minimum,
            "max_abs": possible,
            "unavoidable": direction_loss(model, low, high),
            "gross_excluded": bool(gross > 1.2 * possible or gross < 0.8 * minimum),
        }
        if full:
            item["phase"] = phase_limit(c, low, high)
    return r


def one(d, w, x, old):
    meta, _, t, tag, obs, sim, _ = get_input(d, w, x)
    info = {"issue": meta["issue"], "water": meta["water"], "quarters": len(t)}
    q, v, z = obs["TRN", 20], obs["TRN", 21], obs["TRN", 1]
    level = shift(z, -4 if d < "11-02" else 0)
    model = sim["TRNq"]
    increment = quantum(v[np.isfinite(v)])
    valid = np.isfinite(q + v + model)
    section = valid & np.isfinite(z + level)
    assert section.mean() >= 0.75
    flow = {**info, "increment": increment, "cases": {}}
    area = {**info, "cases": {}}
    rec = load(GAUGE / "rating.json")[d]
    assert rec["train"] == [s for s in ("11-02", "11-19") if s != d]
    for name, keep in masks(tag).items():
        assert velocity(q, v, model, keep) == old["periods"][name]["velocity"]
        k = valid & keep
        flow["cases"][name] = velocity_row(t[k], model[k], v[k], increment, name == "all")
        k = section & keep
        area["cases"][name] = section_row(
            t[k], model[k], v[k], q[k], z[k], level[k], rec["fit"], name == "all"
        )
    return flow, area


def main(w, x, _, out):
    vel = {}
    areas = {}
    before = load(GAUGE / "clock.json")
    for d in KEYS:
        vel[d], areas[d] = one(d, w, x, before[d])
        v = vel[d]["cases"]["all"]
        a = areas[d]["cases"]["all"]
        print(
            d,
            vel[d]["increment"],
            round(v["delay_minutes"], 1),
            round(v["necessary"], 4),
            round(v["needed_90"], 4),
            [round(v["stress"][k]["phase"]["minimum_minutes"], 2) for k in ("centimetre", "three", "five")],
            [round(r["delay_minutes"], 2) for r in a["scenarios"].values()],
            *[round(q["phase"]["minimum_minutes"], 2) for q in a["limits"].values()],
        )
        if d == "10-18":
            for k in ("rising", "retreat"):
                print(k, vel[d]["cases"][k])
                c = areas[d]["cases"][k]
                print(
                    c["n"],
                    c["sim_abs"],
                    c["limits"],
                    [(j, p["wrong"], round(p["observed_abs"], 2)) for j, p in c["scenarios"].items()],
                )
    record(vel, out / "velocity.json")
    record(areas, out / "section.json")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
