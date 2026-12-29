"""Inspect uptake, salinity-independent thermal exposure and clock effects."""

import numpy as np
from az_score import ZONES, score
from bl_score import gate, observed_episodes

from rz_route import build
from rz_source import check, read, save


def stable(t, pred, dates, valid, keep):
    mask = np.isfinite(t) & np.isfinite(np.stack(list(pred.values()))).all(0)
    slim = {k: pred[k] for k in pred if k in keep}
    clean = score(t, slim, dates, mask & valid)
    _, idx = np.unique(dates, return_inverse=True)
    by_date = {}
    for name, v in slim.items():
        err = []
        for i, w in enumerate(np.moveaxis((v - t) ** 2, 1, 0)):
            m = mask[:, i]
            n = np.bincount(idx[m])
            total = np.bincount(idx[m], weights=w[m])
            err.append((total[n > 0] / n[n > 0]).mean())
        by_date[name] = {
            k: np.sqrt(np.mean(np.array(err)[s])) for k, s in ZONES.items()
        }
    out = []
    for first in range(0, len(dates), 14):
        chosen = mask.copy()
        chosen[first : first + 14] = False
        item = score(t, slim, dates, chosen)["scores"]
        out.append(
            {
                "start": first,
                "relative": {
                    k: {
                        l: q[l]["Feather"] - item["base"][l]["Feather"]
                        for l in ("daily", "last")
                    }
                    for k, q in item.items()
                },
            }
        )
    ii = np.arange(0, len(dates), 14)
    spaced = score(t[ii], {k: v[ii] for k, v in slim.items()}, dates[ii], mask[ii])
    return {"clean": clean, "equal": by_date, "omissions": out, "spaced": spaced}


def evaluate(y, selected):
    pred, t, clean, dates, log = build(y, "main")
    support = score(t, pred, dates)
    events = observed_episodes(y, "later", pred, t, dates)
    gates = gate(support, events)
    stress = stable(t, pred, dates, clean, selected)
    for mode in ("civil", "embargo"):
        p, a, _valid, u, info = build(y, mode)
        slim = {k: v for k, v in p.items() if k in selected}
        stress[mode] = {"support": info["main"], "paired": score(a, slim, u)}
    save(f"paths-{y}", log)
    save(f"scores-{y}", support)
    save(f"exposure-{y}", events)
    save(f"stress-{y}", stress)
    print(y, [k for k, v in gates.items() if v["both"]])
    return gates


if __name__ == "__main__":
    check("chosen")
    locked = read("choice")
    assert locked["training"] == 2023
    methods = {
        "base",
        "three",
        "three_two",
        "three_one",
        "three_stored_two",
        "three_two_past",
        "three_two_annual",
        "strict_three_two",
        "small",
        "large",
        locked["alternative"],
        locked["selected"],
    }
    save(
        "results",
        {
            "selected": locked["selected"],
            "seasons": {str(y): evaluate(y, methods) for y in (2024, 2026)},
        },
    )
