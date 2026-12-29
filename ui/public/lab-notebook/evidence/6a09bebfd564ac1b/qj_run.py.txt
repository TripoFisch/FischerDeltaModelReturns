"""Each damaged launch uses the same subsequent independent observations."""

import sys

import numpy as np
from rr_data import prepare as archive

from qj_gaps import MODES, prepare
from qj_metrics import align, assessment, damage, score
from qj_restore import project
from qj_source import YEARS, check, save


def compare(y, data, mode):
    x, z, level, original, hidden = prepare(y, data, mode)
    p, completed, partial, days = project(x, level)
    full = np.arange(96)
    base = score(z, p, full)
    align(y, mode, base)
    sub = {k: p[k] for k in ("flat", "median", "linear", "harmonic", "median_level")}
    support = {
        "valid": x["valid"].sum(),
        "partial": partial.sum(),
        "starts": x["start"][partial],
        "eligible": (partial & (days > 0)).sum(),
        "total_prior_days": days,
    }
    cases = {
        "support": support,
        "full": base,
        "artificial": damage(original, hidden, completed),
    }
    if mode in ("main", "peak", "civil", "embargo"):
        cases.update(
            clean=score(z, sub, full, clean=True),
            spaced=score(z, sub, full[::14]),
            cold=score(z, sub, full, -0.3),
            hot=score(z, sub, full, 0.3),
        )
    if partial.any():
        cases["partial"] = score(z, sub, np.flatnonzero(partial))
    return cases


def trial(y):
    raw = archive(y)
    cases = {k: compare(y, raw, k) for k in MODES}
    for name, v in cases.items():
        save(f"{name}-{y}", v)
    save(f"tests-{y}", assessment(cases))
    print(y, cases["main"]["support"]["partial"], flush=True)


if __name__ == "__main__":
    (mode,) = sys.argv[1:]
    if mode == "fit":
        check("pre")
        save(
            "choice",
            {
                "training_year": 2023,
                "method": "median",
                "prior_days": 6,
                "retains_complete_days": True,
            },
        )
        trial(YEARS[0])
    elif mode == "evaluate":
        check("chosen")
        for y in YEARS[1:]:
            trial(y)
    else:
        raise RuntimeError("unexpected stage")
