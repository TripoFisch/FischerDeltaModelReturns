"""Lock one changed path, retain no change if the control does better."""

import numpy as np
from az_score import score

from rz_flux import checked
from rz_route import build
from rz_source import check, save

if __name__ == "__main__":
    check("pre")
    save("synthetic", checked())
    p, t, _clean, dates, log = build(2023, "main")
    daily = score(t, p, dates)
    b = daily["scores"]["base"]
    ranking = {}
    for k, g in daily["scores"].items():
        if k in ("mean", "last", "base"):
            continue
        ranking[k] = np.mean(
            [g[l][z] / b[l][z] for z in ("FTA", "Feather") for l in ("daily", "last")]
        )
    best = min(ranking, key=ranking.get)
    chosen = best if ranking[best] < 1 - 1e-10 else "base"
    save(
        "choice",
        {"training": 2023, "selected": chosen, "alternative": best, "ratios": ranking},
    )
    save("paths-2023", log)
    save("scores-2023", daily)
    print(log["main"], chosen, best, ranking[best])
