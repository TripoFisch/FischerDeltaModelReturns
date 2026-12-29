"""Hide readings only at launch. No changes to verification observations."""

import az_records
import numpy as np
from qh_forecast import KEY
from rr_data import mean, sample
from rx_model import forecast

MASKS = {
    "peak": np.arange(10, 16),
    "early": np.arange(6),
    "regular": np.arange(2, 24, 4),
}
MODES = ("main", "embargo", "civil", *MASKS)


def prepare(y, archive, mode):
    scenario = mode if mode in ("civil", "embargo") else "main"
    x, z, _ = sample(y, archive, scenario)
    t, a, b, _ = az_records.hourly(y, archive[2], scenario)
    i = np.searchsorted(t, x["start"])
    original = a["FRA25"][i].copy()
    clean = np.isfinite(original).all(-1) & ~b["FRA25"][i].any(-1)
    inputs = x["cycle"][:, -1]
    if mode in MASKS:
        inputs[:, MASKS[mode]] = np.nan
        x["history"][:, -1, 0] = mean(inputs)
        x["last"] = np.where(
            np.isfinite(inputs[:, -1]),
            inputs[:, -1],
            np.where(np.isfinite(inputs[:, -2]), inputs[:, -2], inputs[:, -3]),
        )
        x["valid"] = np.isfinite(x["last"] + mean(inputs))
    np.testing.assert_array_equal(mean(inputs), x["history"][:, -1, 0])
    out, _, _ = forecast(y, x)
    kind = (~np.isfinite(inputs)) & clean[:, None]
    return x, z, out[KEY], original, kind
