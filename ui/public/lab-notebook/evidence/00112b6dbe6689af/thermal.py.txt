"""Assess coincidence of thermal residuals with the rising source signal."""

import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from branches import connect, load, readings
from paired import SITES, study
from timing import HERE, KEYS, get_input, masks, record

WATER = ("TRN", "OH4", "HOL")
ORIGINAL = HERE.parent / "delta_heat_branches_20261230" / "rivers.json"


def errors(x):
    x = x[np.isfinite(x)]
    return (
        {"n": len(x), "bias": float(x.mean()), "rms": float(np.sqrt(np.mean(x * x)))}
        if len(x)
        else {"n": 0}
    )


def parts(e):
    """Decompose on actual observation support. No padding or imputation."""
    out = np.full_like(e, np.nan)
    total = slow = fast = 0.0
    count = 0
    for first in range(0, len(e), 100):
        block = slice(first, first + 100)
        x = e[block]
        n = np.isfinite(x).sum()
        if n < 75:
            continue
        avg = float(np.nanmean(x))
        out[block] = x - avg
        count += 1
        total += float(np.nansum(x * x))
        slow += float(n) * avg * avg
        fast += float(np.nansum(out[block] ** 2))
    assert abs(total - slow - fast) <= 1.0e-9 * max(1.0, total)
    return out, {
        "blocks": count,
        "n": int(np.isfinite(out).sum()),
        "removed": int(np.isfinite(e).sum() - np.isfinite(out).sum()),
        "all": total,
        "means": slow,
        "residual": fast,
    }


def matched(resid, keep, agrees):
    output = []
    for begin in range(0, len(resid), 100):
        sl = slice(begin, begin + 100)
        x = resid[sl]
        eligible = keep[sl] & np.isfinite(x)
        agree = eligible & agrees[sl]
        opposed = eligible & ~agrees[sl]
        if min(agree.sum(), opposed.sum()) < 8:
            continue
        output.append(
            {"block": begin // 100 + 1, "agree": errors(x[agree]), "conflict": errors(x[opposed])}
        )
    return output


def joint(raw, station, actual, periods, q, y):
    valid = np.isfinite(q + y)
    agrees = np.sign(q) == np.sign(y)
    high, ledger = parts(raw)
    info = {"balance": ledger, "all_temperature": errors(raw), "periods": {}}

    def score(mask):
        return {
            "solver": errors(raw[mask]),
            "station": errors(station[mask]),
            "vernal": errors(actual[mask]),
            "within": errors(high[mask]),
            "inflow_effect": errors((actual - raw)[mask]),
        }

    for key, mask in periods.items():
        ok = valid & mask
        info["periods"][key] = {
            "flow_slots": int(ok.sum()),
            "scores": score(ok),
            "agree": score(ok & agrees),
            "conflict": score(ok & ~agrees),
            "blocks": matched(high, ok, agrees),
        }
    return info


def one(d, w, x, db, prior):
    m, _, t, c, obs, sim, _ = get_input(d, w, x)
    _path, a, n, changes, receipt = study(d, x, x / "heatbranches", ("vernalis",))
    assert (
        n == len(t)
        and receipt["water"] == m["water"]
        and receipt["ledgers"]["vernalis"]["hash"] == prior["ledgers"]["vernalis"]["hash"]
    )
    np.testing.assert_array_equal(a["times"][:n], t)
    windows = masks(c)
    output = {}
    for s in WATER:
        if s not in prior["sites"]:
            output[s] = None
            continue
        j = list(SITES).index(s)
        truth = readings(db, s, m["issue"] + 1, int(t[-1]))
        obs_t = np.array([truth.get(stamp, (np.nan, None))[0] for stamp in t])
        e = a["base"][:n, j].astype(float) - obs_t
        station = a["pair"][:n, j].astype(float) - obs_t
        adjust = e + changes["vernalis"][:n, j]
        old = prior["sites"][s]
        assert np.isfinite(e).sum() == old["n"]
        for x0, k, sub in (
            (e, "base", "original"),
            (station, "pair", "original"),
            (adjust, "base", "vernalis"),
        ):
            assert abs(errors(x0)["rms"] - old[k][sub]) < 1.0e-10
        output[s] = joint(e, station, adjust, windows, sim["TRNq"], obs["TRN", 20])
    return {"water": m["water"], "issue": m["issue"], "sites": output}


def main(w, x, ref, out):
    original = load(ORIGINAL)
    with closing(connect(ref)) as db:
        rows = {d: one(d, w, x, db, original[d]) for d in KEYS}
    for d, v in rows.items():
        s = v["sites"]["TRN"]
        if not s:
            continue
        bal = s["balance"]
        print(d, bal["n"], round(bal["means"] / bal["all"], 4))
        if d == "10-18":
            for site, it in v["sites"].items():
                if not it:
                    continue
                for p, r in it["periods"].items():
                    print(
                        site,
                        p,
                        r["scores"]["solver"]["n"],
                        *[round(z.get("rms", -100), 4) for z in r["scores"].values()],
                        *(round(r[k]["within"].get("rms", -100), 4) for k in ("agree", "conflict")),
                        len(r["blocks"]),
                    )
                    if p == "rising":
                        print(
                            "blocks",
                            [
                                (z["block"], round(z["agree"]["rms"], 4), round(z["conflict"]["rms"], 4))
                                for z in r["blocks"]
                            ],
                        )
    record(rows, out / "thermal.json")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
