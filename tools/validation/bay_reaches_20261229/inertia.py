"""Finite cross-section support for a prelaunch pressure experiment."""

from pressure_wave import (
    CASES,
    CHANNEL,
    HERE,
    HOURS,
    SCR,
    area_at,
    auxiliary,
    coeff,
    compare,
    csv_rows,
    data,
    digest,
    history,
    json,
    lsq_linear,
    modes,
    np,
    package,
    readnet,
    save,
    system,
    times,
)
from scipy.optimize import brentq


def envelope(c, s):
    folder = package(c) / ("20261119T1200Z-asof" if c == "nov19" else "run")
    net, _ = readnet(folder / "output/hist_fc_mss.h5", 100, 4)
    (w, src, g, i, last, *_), audit = history(c)
    assert i == s["i"]
    bounds = []
    for idx in s["pt"]:
        j = g.channel_ids.index(int(s["rows"][idx]))
        assert net.channel_ids[j] == g.channel_ids[j]
        a = w.volume[i - 299 : i + 1, j].astype(float) / s["L"][idx]
        ref = a.mean()
        np.testing.assert_allclose(ref, s["A"][idx], rtol=1.0e-10)
        sections = net.channels[j][-1]

        def areas(y):
            return np.array([area_at(sec, np.asarray([y]))[0] for sec in sections])

        lo = min(v[0][0] for v in sections)
        hi = max(v[0][-1] for v in sections) + 10.0
        surface = lambda goal: brentq(lambda y: areas(y).mean() - goal, lo, hi)
        z = surface(ref)
        local = areas(z)
        assert local.min() > 0
        bounds.append(
            dict(
                case=c,
                reach=net.channel_ids[j],
                profiles=len(sections),
                level=z,
                prior_span=surface(a.max()) - surface(a.min()),
                mean=ref,
                small=local.min(),
                large=local.max(),
                early=a.min(),
                late=a.max(),
                spatial_low=min(1.0, ref / local.max()),
                spatial_high=max(1.0, ref / local.min()),
                time_low=ref / a.max(),
                time_high=ref / a.min(),
            )
        )
    return bounds


def limited(sys, prior, observed, kind, omit, box):
    use = np.arange(4) != omit
    z = np.array(
        [
            [r["spatial_low"], r["spatial_high"], r["time_low"], r["time_high"]]
            for r in box
        ]
    )
    ranges = dict(
        survey=z[:, :2],
        level=z[:, 2:],
        common=np.c_[z[:, ::2].max(1), z[:, 1::2].min(1)],
        zero=z[:, :2] * 0 + 1,
    )
    low, high = ranges[kind][use].T - 1.0
    active = (high - low) > 1.0e-8
    response = []
    loss = []
    forces = []
    for k, w in enumerate(sys):
        impedance = w["inertia"][use] * prior[k, use]
        M = w["M"][np.ix_(use, use)]
        response.append(-M * impedance[None, :])
        loss.append((observed - prior)[k, use])
        forces.append(impedance)
    A = np.vstack(response)
    b = np.hstack(loss)
    coeffs = np.zeros(len(low))
    if active.any():
        solution = lsq_linear(
            np.vstack([A.real, A.imag])[:, active],
            np.r_[b.real, b.imag],
            bounds=(low[active], high[active]),
        )
        assert solution.success
        coeffs[active] = solution.x
    assert (coeffs >= low - 1.0e-9).all() and (coeffs <= high + 1.0e-9).all()
    result = np.zeros_like(observed)
    result[:, use] = -np.array(forces) * coeffs[None, :]
    return result, [float(1 + coeffs.min()), float(1 + coeffs.max())]


def run(c, db, reports, screen):
    with np.load(SCR / f"{c}-admittance.npz") as p:
        s = dict(p)
    box = envelope(c, s)
    checks.extend(box)
    i = int(s["i"])
    t = s["t"]
    issue = t[i]
    phase = np.arange(-287, 1) / 4
    history = issue + phase * 3600
    q = s["raw"]
    prior = []
    observed = []
    masks = []
    rec = json.loads((HERE / f"{c}-current-check.json").read_text())
    for j, ch in enumerate(CHANNEL):
        x = np.interp(history, t[1 : i + 1] - 150, q[1 : i + 1, j])
        z = np.array([db[ch].get(v, [np.nan])[0] for v in history])
        co = coeff(x, z)
        assert co is not None
        p = modes(phase, x)
        prior.append(p)
        observed.append(p * (co[0] + 1j * co[1] * HOURS[0] / HOURS))
        masks.append(int(np.isfinite(z).sum()))
    prior = np.array(prior).T
    observed = np.array(observed).T
    target = t[i + 3 :: 3]
    h = (target - issue) / 3600
    # Pre-issue modal pressure only. Leave the original boundary and transfer intact.
    T = times(h)
    x = np.array([np.interp(target, t[i + 1 :] - 150, v) for v in q[i + 1 :].T]).T
    forecasts = dict(solver=x)
    metadata = dict(meter_support=masks)
    for storage in [True]:
        waves = [system(s, k, storage) for k in HOURS]
        metadata["mobile" if storage else "rigid"] = [
            dict(
                residual=v["residual"],
                condition=v["condition"],
                n_components=v["n_islands"],
            )
            for v in waves
        ]
        for kind in ("survey", "level", "common", "zero"):
            hold = x.copy()
            for omit in range(-1, 4):
                a, b = limited(waves, prior, observed, kind, omit, box)
                if kind == "zero":
                    assert not np.any(a)

                def modes_here(key):
                    return np.array([u[key] @ head for u, head in zip(waves, a)])

                delta = (T @ modes_here("M")).real
                if omit < 0:
                    forecasts[kind] = x + delta
                else:
                    hold[:, omit] += delta[:, omit]
                velocity = abs(modes_here("q")).sum(0) / np.tile(s["A"], 2)
                stage = abs(modes_here("v")).sum(0)
                j = int(np.argmax(velocity)) % len(stage)
                flow = abs(modes_here("trunk")).sum()
                screen.append(
                    dict(
                        case=c,
                        arm=kind,
                        excluded=int(list(CHANNEL)[omit]) if omit >= 0 else None,
                        min_factor=b[0],
                        max_factor=b[1],
                        velocity_bound=velocity.max(),
                        max_at=int(s["rows"][j]),
                        cut_bound=max(velocity[np.tile(s["rows"], 2) == 333]),
                        stage_bound=stage.max(),
                        stage_at=int(s["rows"][stage.argmax()]),
                        pressure_bound=abs(np.array(a)).sum(0).max(),
                        external_flow_bound=flow,
                        fit_error=np.linalg.norm((observed - prior) - modes_here("M")),
                        correction_rms=np.mean(delta**2) ** 0.5,
                    )
                )
            forecasts[kind + "omit"] = hold
    np.testing.assert_array_equal(forecasts["zero"], x)
    np.testing.assert_array_equal(forecasts["zeroomit"], x)
    metadata["outputs"] = {k: digest(v) for k, v in forecasts.items()}
    save(c + "-envelope-solve.json", metadata)
    for j, (ch, site) in enumerate(CHANNEL.items()):
        auxiliary(
            c,
            site,
            target,
            rec[str(ch)],
            db[ch],
            {k: v[:, j] for k, v in forecasts.items()},
            reports,
        )
    print(c, flush=True)


if __name__ == "__main__":
    checks = []
    reports = []
    screen = []
    db = data()
    for c in CASES:
        run(c, db, reports, screen)
    csv_rows("inertia-sections", checks)
    csv_rows("inertia-screen", screen)
    csv_rows("meter-score-inertia", reports)
    compare("inertia")
