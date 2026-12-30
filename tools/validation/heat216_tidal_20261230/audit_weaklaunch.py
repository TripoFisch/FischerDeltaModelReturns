"""Check paired weaklaunch evidence without research archives."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from math import sqrt

from compare import compare
from phase_check import phases, rows
from records import finish, load
from weather_review import avg


def inspect(folder):
    raw = load(folder / "weaklaunch.json")
    checks = compare(raw, [])
    checks["phases"] = phases(raw)
    for group in ("earlier", "additional", "fixed", "new"):
        review = {}
        for d, sites in rows(raw, group).items():
            diagnostics = {}
            for s, v in sites.items():
                data = v["scores"]
                e = data["band"]["all"][1:]
                for j, (mu, m, w) in enumerate(v["phases"]["error"]):
                    assert (
                        abs(mu - data["bias"][j]) < 1e-10
                        and abs(e[j] ** 2 - mu**2 - m - w) < 1e-9
                        and min(m, w) >= 0
                    )
                mu, m, w = v["phases"]["error"][-1]
                diagnostics[s] = {
                    "water": e[0],
                    "hold": e[1],
                    "rolling": e[-1],
                    "bias": mu,
                    "bias_fraction": mu**2 / e[-1] ** 2,
                    "between": m / e[-1] ** 2,
                    "within": w / e[-1] ** 2,
                    "perfect_cycle": sqrt(mu**2 + m),
                }
            row = avg(list(diagnostics.values()))
            row.update(
                n=len(diagnostics),
                warm=sum(r["bias"] > 0 for r in diagnostics.values()),
                joint=sum(
                    r["rolling"] < min(r["hold"], r["water"])
                    for r in diagnostics.values()
                ),
            )
            row["lost"] = row["rolling"] >= min(row["hold"], row["water"])
            row["unreachable_by_cycle"] = row["perfect_cycle"] >= min(
                row["hold"], row["water"]
            )
            review[d] = row
        checks[group + "_launch"] = review
    return checks


if __name__ == "__main__":
    finish("weaklaunch", inspect)
