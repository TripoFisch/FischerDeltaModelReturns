"""Apply the same offset range and signed response to both seasons."""

import numpy as np
from rc_kernel import convolve
from rs_model import calendar, configuration
from rx_schedule import BAND, DAY, move, project, stamp
from rz_flux import inlet
from sp_model import target


def goals(y, t, n, spring):
    if spring:
        return target(y, t, n)
    starts = np.array([stamp(f"{y}-{s}") for s in ("08-16", "09-01", "10-01")])
    lag = (t[:, None, None] + np.arange(-1, 14)[None, :, None] * DAY - starts) / DAY
    return (
        (60 + np.clip((lag + n) / n, 0, 1) @ np.array([-2.0, -6.0, -1.0]) - 32) * 5 / 9
    )


def options(y, x, spring):
    initial = x["ORF25"]
    sign = 1 if spring else -1
    t = x["start"]
    aim = goals(y, t, 1, spring)
    step = move(aim)
    samples = []
    for n in (1, 3, 7):
        v = goals(y, t, n, spring)
        for offset in range(-4, 5):
            z = v + offset * 5 / 9
            d = -sign * project(-sign * initial, -sign * z, bounded=True)
            samples.append(d)
            assert not (sign * d < -1e-10).any()
            assert not (sign * (d - move(v)) > 1e-10).any()
    cube = np.stack(samples)
    limited, mid, seven = cube[4::9]
    if not spring and y <= 2023:
        former, _ = calendar(y, t, initial)
        for key, v in (
            ("limited", limited),
            ("three", mid),
            ("seven", seven),
            ("step", step),
        ):
            np.testing.assert_allclose(former[key], v, rtol=0, atol=1e-10)
    # An edge correction may only operate during an actual step.
    edge = -sign * project(-sign * initial, -sign * aim, width=BAND, bounded=True)
    blend = cube.mean(0)
    _, _, _, atten, valid = configuration(x)
    headroom = np.maximum(0.0, (65.0 - 32) * 5 / 9 - x["FRA25"]) / np.maximum(
        atten, 1e-6
    )
    allowed = np.where(valid & np.isfinite(headroom), headroom, np.inf)
    ceiling = np.minimum(step, allowed[:, None]) if spring else step
    min_temp = x["minimum"]
    floor = np.minimum(0, min_temp - initial)
    reserve = (x["storage"] < 1e6) & np.isfinite(floor)
    cold = np.where(reserve[:, None], np.maximum(blend, floor[:, None]), blend)
    return {
        "step": step,
        "limited": limited,
        "three": mid,
        "seven": seven,
        "edge": edge,
        "cool": np.minimum(blend, 0.0),
        "warm": np.maximum(blend, 0.0),
        "ceiling": ceiling,
        "ensemble": blend,
        "reserve": cold,
    }, cube


def transfers(x):
    q, w, ok, atten, low = configuration(x)
    coeff = inlet(q, "one")

    def response(v):
        fast = np.where(low[:, None], v * atten[:, None], 0.0)
        linked = np.where(
            ok,
            (1 - w[:, None]) * fast
            + w[:, None] * convolve(coeff, np.where(ok, v, 0.0)),
            0.0,
        )
        return (v, fast, linked, 0.5 * linked, 0.5 * linked)

    return response, low, ok[:, 0], atten
