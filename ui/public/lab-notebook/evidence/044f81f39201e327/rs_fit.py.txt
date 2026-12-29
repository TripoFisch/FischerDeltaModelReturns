"""Seal the prior-year error samples before reading the independent source."""

from rr_band import calibration
from rr_metrics import groups, scores

from rs_data import KEYS, panel, sample
from rs_model import PRIMARY, predict
from rs_source import check, save


def controls(pred, method):
    return {k: pred[k] for k in ("mean", method)}


def prepare():
    raw, _ = panel(2023)
    data, z, s = sample(2023, raw, "main")
    p, c = predict(2023, data)
    choice = dict(zip(KEYS, PRIMARY, strict=True))
    errors = {k: calibration(z[k], controls(p[k], choice[k])) for k in KEYS}
    assert min(len(a) for v in errors.values() for row in v.values() for a in row) >= 50
    info = {
        "support": s,
        "coverage": c,
        "comparison": {k: scores(z[k], p[k], groups(96)["full"]) for k in KEYS},
    }
    return choice, errors, info


if __name__ == "__main__":
    check("pre")
    names, residuals, development = prepare()
    save("choice", names)
    save("residuals", residuals)
    save("development", development)
    print(names)
