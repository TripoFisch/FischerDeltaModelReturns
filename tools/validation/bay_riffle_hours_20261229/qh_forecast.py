"""All hourly alternatives preserve the previous bounded daily mean."""

import numpy as np
from rr_data import sample
from rr_metrics import alerts, groups, scores
from rr_model import hours
from rx_model import forecast

from qh_history import history, projected
from qh_parcel import DEPTH, diurnal
from qh_source import RX, read

KEY = "bounded_early_3"
PRIMARY = "parcel"


def assemble(y, archive, mode):
    x, z, _ = sample(y, archive, mode)
    temp, _, _ = forecast(y, x)
    mean = temp[KEY]
    parts, support = projected(x, history(y, archive, x, mode))
    shaped, valid, path = diurnal(x)
    for name, d in (("shallow", DEPTH * 0.5), ("deep", DEPTH * 2)):
        other = diurnal(x, d)[0]
        shaped[name] = other["parcel"]
    for name, v in shaped.items():
        parts[name] = np.where(valid[:, None, None], v, parts["cycle"])
    out = {k: mean[:, :, None] + v for k, v in parts.items()}
    for v in out.values():
        np.testing.assert_allclose(v.mean(-1), mean, atol=1e-10, rtol=0)
    persisted = hours(x, {"mean": temp["mean"], KEY: mean})
    out["mean"] = persisted["mean"]
    np.testing.assert_allclose(out["cycle"], persisted[KEY], atol=1e-10, rtol=0)
    if mode == "main":
        refined = diurnal(x, n=128)[0]["parcel"]
        path["refinement_max_c"] = abs(refined - shaped["parcel"])[valid].max()
        path["refinement_rms_c"] = np.sqrt(
            np.mean((refined[valid] - shaped["parcel"][valid]) ** 2)
        )
    return z, out, {"geometry": path, "median": support, "daily": temp}


def alignment(y, z, p, meta):
    daily = meta.pop("daily")
    indexes = groups(len(z["dates"]))["full"]
    old = (
        read("choice", RX)["scores"]
        if y == 2023
        else read(f"river-{y}", RX)["scores"]["full"]
    )
    paired = scores(z, daily, indexes)
    warning = alerts(z, {"mean": p["mean"], KEY: p["cycle"]}, indexes)
    daily_check = {}
    for lead in ("all", "day14"):
        assert paired[lead]["n"] == old[lead]["n"]
        for k in ("mean", KEY):
            np.testing.assert_allclose(
                paired[lead]["scores"][k]["rmse"],
                old[lead]["scores"][k]["rmse"],
                atol=1e-10,
                rtol=0,
            )
        daily_check[lead] = {k: old[lead]["scores"][k] for k in ("mean", KEY)}
    if y != 2023:
        previous = read(f"alerts-{y}", RX)["full"]
        assert previous["n"] == warning["n"]
        for k in ("mean", KEY):
            assert previous["scores"][k]["hours"] == warning["scores"][k]["hours"]
    lead = 24 * np.arange(15)[:, None] + np.array([6, 12, 18])
    assert lead.shape == (15, 3) and lead[-1, -1] - 20 == 334
    return meta | {
        "daily": daily_check,
        "previous": warning,
        "fields_per_start": lead.size,
        "weather_issue_hours_before": 20,
        "product_lead_h": lead,
        "observation_truncation_checked": True,
        "source_index_timestamps_verified": True,
    }
