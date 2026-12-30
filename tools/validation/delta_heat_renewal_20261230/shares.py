"""A diagnostic mixture of water survival and atmospheric thermal memory."""

import json
import sys
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pairing
from agreement import fraction
from contrast import AGREEMENT, KEYS, connect, generate, load, matched, verify
from waves import smooth

VARIANTS = ("partition", "water", "trend")
METHODS = ("moving", *VARIANTS)


def share(lead, z, weather, other, water, pulse):
    u = np.clip(water, 0.0, 1.0)
    t = np.clip(pulse, 0.0, 1.0)
    m = np.minimum(u, t)
    assert len(lead) == len(u) and np.all(m >= 0) and np.all(u <= 1)
    slow = smooth(lead, weather)
    prior = smooth(lead, other)
    x = slow - slow[0]
    a = np.mean(z) + weather - slow
    b = a + x * fraction(x, prior - prior[0])
    fade = np.maximum(0.0, 1.0 - lead / 90000)
    mixed = {
        "partition": m * a + (u - m) * b + (1.0 - u) * other,
        "water": u * b + (1.0 - u) * other,
        "trend": b,
    }
    return {k: fade * z[-1] + (1.0 - fade) * v for k, v in mixed.items()}, {
        "max_excess": float(max(0.0, max(t - u))),
        "n_excess": int((t > u).sum()),
        "n_clip": int(((pulse != t) | (water != u)).sum()),
        "mean_heat_weight": float(np.mean(u - m)),
        "n_hours": len(lead) / 4,
    }


def main(folder, db):
    verify(folder.parent)
    out = folder / "shares"
    out.mkdir(exist_ok=True)
    with closing(connect(db)) as conn:
        for d in KEYS:
            generate(folder, out, d, conn, share)
    with patch.object(pairing, "WINDOWS", KEYS), patch.object(pairing, "MODES", ("base", *METHODS)):
        report = pairing.summary(out, db)
    matched(report, load(AGREEMENT), VARIANTS)
    earlier = load(folder / "contrast.json")
    for d, case in report["issues"].items():
        for b, v in case["metrics"].items():
            for s, r in v.items():
                for k in ("base", "moving", "hold"):
                    assert r[k] == earlier["issues"][d]["metrics"][b][s][k]
    print(report["regions"]["all"]["mean"])
    print(
        {
            m: (a["hold"]["wins"], a["discount_wins"], a["moving"]["wins"], a["passed"])
            for m, a in report["checks"].items()
        }
    )
    (folder / "shares.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
