"""How well a model series follows the measured one: the measures the
validation reports beside the cycle's own mean absolute differences (#124,
#126).

- bias: the mean of model less measured;
- RMSE: the root of the mean squared difference;
- r: the correlation;
- KGE, the Kling-Gupta efficiency (Gupta et al. 2009, ref:gupta2009):
  1 - sqrt((r - 1)^2 + (alpha - 1)^2 + (beta - 1)^2), alpha the ratio of
  the standard deviations and beta of the means, model to measured. 1 is a
  perfect fit; below -0.41 a series does worse than the measured mean would.

Only times where both have a value count.
"""

from __future__ import annotations

import math

import numpy as np


def scores(model, measured) -> dict:
    m, o = np.asarray(model, dtype=float), np.asarray(measured, dtype=float)
    ok = np.isfinite(m) & np.isfinite(o)
    if ok.sum() < 3:
        return {"n": int(ok.sum())}
    m, o = m[ok], o[ok]
    r = float(np.corrcoef(m, o)[0, 1]) if m.std() > 0 and o.std() > 0 else float("nan")
    alpha = float(m.std() / o.std()) if o.std() > 0 else float("nan")
    beta = float(m.mean() / o.mean()) if o.mean() != 0 else float("nan")
    kge = 1 - math.sqrt((r - 1) ** 2 + (alpha - 1) ** 2 + (beta - 1) ** 2)

    def rd(x: float, k: int) -> float | None:
        return round(x, k) if math.isfinite(x) else None

    return {"n": int(ok.sum()), "measured_mean": rd(float(o.mean()), 2), "model_mean": rd(float(m.mean()), 2),
            "bias": rd(float((m - o).mean()), 3), "rmse": rd(float(np.sqrt(((m - o) ** 2).mean())), 3),
            "mae": rd(float(np.abs(m - o).mean()), 3), "r": rd(r, 4), "kge": rd(kge, 4)}
