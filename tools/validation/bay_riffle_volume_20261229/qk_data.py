"""Issue-time input histories and references at Robinson Riffle."""

import numpy as np
from qt_data import assemble, hours
from rr_data import prepare, sample
from rr_energy import AREA
from rs_model import calendar, configuration
from rx_model import forecast

from qk_source import QI, read


def calibrate():
    lag = read("sites-summer-2024", QI)["pairs"]["ORF_FRA"]["changes"]["24"]["peak"][
        "lag"
    ]
    assert lag == 11
    x, _ = assemble(2024, True, "main")
    flow = x["TFB20"] + x["ORF20"]
    valid = (x["TFB20"] >= 0) & (x["ORF20"] >= 0) & (flow > 0) & np.isfinite(flow)
    assert len(flow) == 39 and valid.sum() > 30
    q = np.median(flow[valid])
    volume = q * lag * 3600
    return {
        "hours": lag,
        "flow": q,
        "n": valid.sum(),
        "volume": volume,
        "depth": volume / AREA,
        "old_depth": 0.6,
    }


def inputs(y, mode):
    x, answers = assemble(y, False, mode)
    z = answers["FRA25"]
    t, data, _, pivot, issues = hours(y, False, mode)
    ix = np.searchsorted(t, issues)
    hist = ix[:, None] + np.arange(-4, 1)
    assert (hist >= 0).all() and (t[hist] <= issues[:, None]).all()
    recent = data["ORF25"][hist].reshape(len(ix), -1).copy()
    late = (mode == "embargo") | ((mode == "civil") & (issues < pivot))
    recent[late, -1] = np.nan
    q = x["TFB20"] + x["ORF20"]
    _, _, _, gain, ok = configuration(x)
    no_weather = y <= 2022
    if no_weather:
        d = calendar(y, issues, x["ORF25"])[0]["three"]
        raw = np.broadcast_to(x["FRA25"][:, None], d.shape)
        ref = raw + np.where(ok[:, None], gain[:, None] * d, 0.0)
    else:
        first, truth, _ = sample(y, prepare(y), mode)
        p, up, _ = forecast(y, first)
        d = up["bounded_early_3"] - up["fixed"]
        ref = p["bounded_early_3"]
        for k in ("hours", "daily", "dates", "clean"):
            np.testing.assert_array_equal(z[k], truth[k])
        np.testing.assert_allclose(
            ref,
            p["clear"] + np.where(ok[:, None], gain[:, None] * d, 0.0),
            atol=1e-10,
            rtol=0,
        )
    current = x["FRA25"][:, None]
    last = x["FRA25_last"][:, None]
    valid = np.isfinite(current + last)
    base = {
        "now": ref,
        "mean": np.broadcast_to(current, d.shape),
        "last": np.broadcast_to(last, d.shape),
    }
    base = {k: np.where(valid, v, np.nan) for k, v in base.items()}
    return {
        "base": base,
        "history": recent,
        "later": late,
        "flow": q,
        "admit": ok & valid[:, 0],
        "start": issues,
        "initial": x["ORF25"],
        "change": d,
        "attenuation": gain,
        "cycle": x["FRA25_cycle"],
    }, z
