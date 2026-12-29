"""Cycle-equivalent storage of each wet pixel and potential exchange opening."""

import sys
from pathlib import Path

import numpy as np
from prism_balance import Basin, G
from shoal_stress import modes

import bay_extent as extent
from route import (
    BANK,
    PAIR,
    PIX,
    PREVIOUS,
    WORK,
    YEAR,
    frozen,
    load,
    mesh,
    old,
    read,
    save,
    sha,
)

PIXEL_AREA = float(PIX * PIX)


def clipped_slope(h, stage):
    """Cov(stage, positive depth above h) divided by variance of stage."""
    a = np.sort(stage)
    mean = a.mean()
    x = a - mean
    variance = x @ x
    assert variance > 1.0e-10
    # Accumulate from the top, avoiding cancellation at mostly dry sills.
    S = np.r_[np.cumsum(x[::-1])[::-1], 0.0]
    P = np.r_[np.cumsum((x * x)[::-1])[::-1], 0.0]
    j = np.searchsorted(a, h, side="right")
    rate = (P[j] - (h - mean) * S[j]) / variance
    assert min(rate) >= -1.0e-11 and max(rate) <= 1.0 + 1.0e-11
    # The derivative is exactly zero or unity beyond both ends.
    rate[j == len(a)] = 0.0
    rate[j == 0] = 1.0
    return np.clip(rate, 0.0, 1.0)


def volume(h, stage):
    """Independent water-volume sum, ordering sills rather than times."""
    h = np.sort(h)
    j = np.searchsorted(h, stage)
    total = np.r_[0.0, np.cumsum(h)]
    return j * stage - total[j]


def check():
    x = np.cos(2.0 * np.pi * np.arange(500) / 500)
    h = np.array([-4.0, 0.0, 4.0, -0.2, -0.3, 0.2, 0.2])
    v = clipped_slope(h, x)
    np.testing.assert_allclose(v[:3], [1.0, 0.5, 0.0], atol=1.0e-12, rtol=0.0)
    err = 0.0
    for stage in (
        x,
        np.repeat(x, 2),
        x[37::-1].tolist() + x[:37:-1].tolist(),
        x + 0.3 * np.sin(3 * x) + 0.04,
    ):
        stage = np.array(stage)
        v1 = clipped_slope(h, stage)
        y = np.maximum(0.0, stage[:, None] - h)
        u = stage - stage.mean()
        err = max(
            err, max(abs(v1 - (u @ y) / (u @ u))), max(abs(y.sum(1) - volume(h, stage)))
        )
    assert err < 1.0e-11
    return {"exact": v.tolist(), "maximum_error": err}


def data(tag, epoch):
    assert epoch in YEAR and tag in PAIR
    code = PAIR[tag]
    state = read(PREVIOUS / f"trial-{epoch}-{code}.json")
    assert state["admissible"]
    path = PREVIOUS / state["file"]
    assert sha(path) == state["sha256"]
    values = dict(np.load(path, allow_pickle=False))
    speed = BANK / f"rate-{epoch}-{code}.npz"
    scales = dict(np.load(speed, allow_pickle=False))
    grid, stations, ref = old.survey(tag)
    model = Basin(grid)
    rate = scales["rate"]
    np.testing.assert_allclose(
        rate, G * 0.02**2 * model.depth ** (-4.0 / 3.0) * scales["speed"], rtol=1.0e-12
    )
    assert np.all(rate >= 0.0)
    model.rate = rate
    keys = values["stations"].tolist()
    assert keys == list(mesh.VALID)
    obs = [stations[k] for k in keys]
    probes = np.array([r["patch"] for r in obs])
    assert probes[0] == ref and np.array_equal(probes, values["nodes"])
    rotation = old.pm.orientation(obs)
    _, law, coef, design = old.fit(epoch)
    forcing = modes(law, coef, design, ref, "compound")
    labels = values["names"].tolist()
    response = []
    worst = []
    for name, w, c in zip(
        forcing.names, forcing.freq, forcing.coefficients, strict=True
    ):
        j = labels.index(name)
        trial = model.solve(w)
        force, levels, meters = old.pm.extract(trial, probes, rotation)
        worst.extend(
            [
                abs(force - values["unit_boundary_at_sf"][j]),
                abs(levels - values["level"][j]).max(),
                abs(meters - values["velocity"][j]).max(),
            ]
        )
        response.append(trial.level * (c / force))
    assert max(worst) < 1.0e-9
    audit = {
        "reference": path.name,
        "sha256": sha(path),
        "label": forcing.names,
        "rate": speed.name,
        "rate_sha256": sha(speed),
        "maximum_difference": max(worst),
    }
    return grid, model, np.stack(response, axis=1), forcing, audit


def split(owner, ids, sill):
    roots = ids >= 0
    cells = owner >= 0
    groups = []
    for step in (0, 1):
        a = (
            (slice(None, -1), slice(None))
            if step == 0
            else (slice(None), slice(None, -1))
        )
        b = (
            (slice(1, None), slice(None))
            if step == 0
            else (slice(None), slice(1, None))
        )
        valid = cells[a] & cells[b] & ~(roots[a] & roots[b])
        route = valid & (roots[a] ^ roots[b]) & (owner[a] == owner[b])
        side = valid & (owner[a] != owner[b])
        assert not (route & side).any()
        groups.append(
            (
                owner[a][route],
                np.maximum(sill[a][route], sill[b][route]),
                owner[a][side],
                owner[b][side],
                np.maximum(sill[a][side], sill[b][side]),
            )
        )
    return tuple(np.concatenate(x) for x in zip(*groups, strict=True))


def aggregate(ids, routes, response, terms):
    owner = routes["owner"]
    roots = ids >= 0
    assert np.array_equal(ids[roots], owner[roots])
    mask = owner >= 0
    pixel = routes["sill"][mask]
    mobile = roots[mask]
    group = owner[mask]
    order = np.argsort(group, kind="stable")
    cum = np.r_[0, np.cumsum(np.bincount(group))]
    assert len(cum) == len(response) + 1
    rates = np.zeros(len(pixel))
    basis = np.r_[terms.real.T, -terms.imag.T]
    signal = np.c_[response.real, response.imag]
    worst = 0.0
    max_pair = None
    range_eta = [np.inf, -np.inf]
    for start in range(0, len(response), 128):
        samples = signal[start : start + 128] @ basis
        range_eta[0] = min(range_eta[0], samples.min())
        range_eta[1] = max(range_eta[1], samples.max())
        for i, z in enumerate(samples, start):
            idx = order[cum[i] : cum[i + 1]]
            thresholds = pixel[idx]
            rates[idx] = clipped_slope(thresholds, z)
            w = z - z.mean()
            brute = volume(thresholds, z) @ w / (w @ w)
            error = abs(brute - rates[idx].sum()) / max(1.0e-15, abs(brute))
            if error > worst:
                worst = error
                max_pair = i
    assert worst < 1.0e-8
    active = PIXEL_AREA * np.bincount(group, weights=rates * mobile)
    extra = PIXEL_AREA * np.bincount(group, weights=rates * ~mobile)
    assert min(active) > 0.0 and min(extra) >= 0.0
    # Contacts on a single patch fill its additional storage. The other set
    # crosses between owners and contributes a dissipative lateral exchange.
    assign, crest, a, b, t = split(owner, ids, routes["sill"])

    def speed(x, th):
        v = np.empty(len(x))
        for start in range(0, len(x), 96):
            s = slice(start, start + 96)
            head = x[s] @ basis - th[s, None]
            v[s] = np.sqrt(G * np.maximum(0.0, head)).mean(axis=1)
        return v

    opening = np.bincount(
        assign, weights=PIX * speed(signal[assign], crest), minlength=len(response)
    )
    coefficient = 0.5 * PIX * speed(0.5 * (signal[a] + signal[b]), t)
    missing = np.flatnonzero((opening <= 0.0) & (extra > 0.0))
    tau = np.divide(extra, opening, out=np.zeros_like(extra), where=opening > 0.0)
    keep = coefficient > 0.0
    fields = {
        "active": active,
        "extra": extra,
        "tau": tau,
        "opening": opening,
        "a": a[keep],
        "b": b[keep],
        "width": coefficient[keep],
    }
    stats = {
        "worst_relative_direct": worst,
        "cell_at_worst": max_pair,
        "min_max_training_m": [float(k) for k in range_eta],
        "samples": len(terms),
        "active_m2": float(active.sum()),
        "extra_m2": float(extra.sum()),
        "total_m2": float((active + extra).sum()),
        "available_m2": float((~mobile).sum() * PIXEL_AREA),
        "positive_additions": int(np.sum(extra > 0.0)),
        "original_pixels": int(mobile.sum()),
        "reduced_pixels": int(np.sum(mobile & (rates < 1.0 - 1.0e-12))),
        "contributing_pixels": int(np.sum(~mobile & (rates > 0.0))),
        "edges": len(a),
        "active_contacts": int(keep.sum()),
        "opening_terms": len(assign),
        "lateral_m2_s": float(coefficient.sum()),
        "fill_m2_s": float(opening.sum()),
        "unavailable_indices": missing.tolist(),
        "unfed_m2": float(extra[missing].sum()),
        "delay_s": np.quantile(tau[tau > 0.0], [0, 0.5, 0.9, 0.99, 1]).tolist()
        if (tau > 0.0).any()
        else [],
    }
    return fields, stats


def prepare(tag, epoch):
    lock = frozen("capacity")
    assert frozen("domain") == read("domain.json")["lock"]
    grid, model, response, forcing, audit = data(tag, epoch)
    routes = load(tag)
    ids = grid["ids"]
    np.testing.assert_array_equal(extent.source()["connected"], ids >= 0)
    field, stats = aggregate(ids, routes, response, forcing.terms)
    second, shift = aggregate(ids, routes, response, forcing.shifted)
    assert np.all(field["active"] <= model.c + 1.0e-6)
    difference = abs(shift["total_m2"] / stats["total_m2"] - 1.0)
    good = bool(difference < 0.005)
    allow = (
        good and not stats["unavailable_indices"] and not shift["unavailable_indices"]
    )
    result = {
        "lock": lock,
        "grid": tag,
        "year": epoch,
        "source": audit,
        "prior": float(model.c.sum()),
        "stats": stats,
        "alternate": shift,
        "difference": difference,
        "alternate_l1_m2": float(
            abs(
                field["active"] + field["extra"] - second["active"] - second["extra"]
            ).sum()
        ),
        "passing": good,
        "allow_delay": allow,
    }
    dest = "area-" + epoch + "-" + tag
    file = WORK / (dest + ".npz")
    assert not file.exists() and not Path(dest + ".json").exists()
    np.savez_compressed(file, **field)
    result.update(file=file.name, sha256=sha(file))
    save(dest, result)
    print(
        epoch,
        tag,
        good,
        allow,
        stats["active_m2"],
        stats["extra_m2"],
        stats["delay_s"],
        difference,
        flush=True,
    )


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        assert not Path("analytic.json").exists()
        save("analytic", {"tests": check(), "lock": frozen("capacity")})
    else:
        assert read("analytic.json")["lock"] == frozen("capacity")
        for y in sys.argv[1:]:
            assert y in YEAR
            for k in PAIR:
                prepare(k, y)
