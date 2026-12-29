"""Energy in degree Celsius times volume, divided by total water volume."""

import numpy as np

LOSS = 0.2
# share of total storage in north, fraction in surface, vertical exchange per day
CASES = {
    "one": (0.0, 0.0, 0.0),
    "two": (1 / 3, 0.0, 0.0),
    "even": (0.5, 0.0, 0.0),
    "short": (0.2, 0.0, 0.0),
    "vertical": (0.0, 0.25, 0.25),
    "coupled": (1 / 3, 0.25, 0.25),
    "strong": (1 / 3, 0.25, 1.0),
    "weak": (1 / 3, 0.25, 0.1),
    "half": (1 / 3, 0.5, 0.25),
}


def pools(north):
    assert 0 <= north < 1
    return np.array([north, 1.0 - north] if north else [1.0])


def start(t_in, t_out, flow, params, loss=LOSS):
    # Equilibrium inversion of the final deep temperature. Deep water
    # feels the atmospheric and exchange conductances in series.
    north, skin, exchange = params
    assert 0 <= skin < 1 and loss > 0 and (not skin or exchange > 0)
    a = pools(north)
    assert np.all(flow >= 0)
    gain = loss * exchange / (loss + exchange) if skin else loss
    attenuation = flow[:, None] / (flow[:, None] + a * gain)
    g = np.cumprod(attenuation, axis=-1)
    forcing = t_in + (t_out - t_in) / (1 - g[:, -1])
    channel = forcing[:, None] + (t_in - forcing)[:, None] * g
    surface = (
        (exchange * channel + loss * forcing[:, None]) / (exchange + loss)
        if skin
        else channel.copy()
    )
    np.testing.assert_allclose(channel[:, -1], t_out, atol=1e-10, rtol=0)
    return channel, surface, forcing


def step(channel, surface, flow, inlet, sky, params, dt, loss=LOSS):
    # Solve each local 2 by 2 system implicitly in the direction of flow.
    # Surface exchange cancels exactly in the total heat equation.
    north, skin, exchange = params
    a = pools(north)
    past = channel * (1 - skin) + surface * skin
    x = np.empty_like(channel)
    z = np.empty_like(surface)
    arriving = inlet
    moved = dt * flow
    for i, f in enumerate(a):
        if not skin:
            v = f * dt * loss
            exit_t = (f * channel[:, i] + moved * arriving + v * sky) / (f + moved + v)
            upper = exit_t
        else:
            w = dt * exchange * f
            alpha = (1 - skin) * f + w + moved
            beta = skin * f + w + dt * f * loss
            rhs = (1 - skin) * f * channel[:, i] + moved * arriving
            top = skin * f * surface[:, i] + dt * f * loss * sky
            exit_t = (rhs + w * top / beta) / (alpha - w * w / beta)
            upper = (top + w * exit_t) / beta
        x[:, i] = arriving = exit_t
        z[:, i] = upper
    stored = ((x * (1 - skin) + z * skin) - past) @ a
    external = moved * (inlet - arriving) + dt * loss * (sky - z @ a)
    return x, z, stored - external


def integrate(initial, flow, inlet, sky, params, substeps=8):
    x, z = initial
    leaving = []
    residual = 0.0
    limit = 0.0
    for q, w in zip(flow.T, sky.T, strict=True):
        a = []
        for _ in range(substeps):
            bounds = np.column_stack([x, z, inlet, w])
            x, z, r = step(x, z, q, inlet, w, params, 1 / substeps)
            residual = max(residual, float(abs(r).max()))
            t = np.column_stack([x, z])
            limit = max(
                limit,
                float((t.max(1) - bounds.max(1)).max()),
                float((bounds.min(1) - t.min(1)).max()),
            )
            a.append(x[:, -1])
        leaving.append(np.mean(a, axis=0))
    assert residual < 1e-9 and limit < 1e-9
    return np.stack(leaving, axis=1), residual, limit
