"""Contrast a local offset with sensitivity to heat carried by the water at issue."""

import json
import sys
from contextlib import closing
from pathlib import Path
from statistics import mean
from unittest.mock import patch

import numpy as np
import pairing
from judge import checks
from measure import connect
from memory import SITES, digest, readings
from parcels import verify
from restart import KEYS
from validate import load, summarize

HERE = Path(__file__).resolve().parent
AGREEMENT = HERE.parent / "delta_temp_cycles_20261230" / "agreement.json"
NEW = ("fade", "moving", "local", "cycles")


def basis(h):
    return np.column_stack(
        [np.ones_like(h), h, *[f(2 * np.pi * h / p) for f in (np.sin, np.cos) for p in (24, 745 / 60)]]
    )


def adjust(h, residual, held, lead, sim, sensitivity):
    """Hours relative to issue. The input history must end at or before issue."""
    assert len(h) == len(residual) and np.all(h <= 0) and np.all(np.diff(h) > 0)
    assert np.all(lead > 0) and len(lead) == len(sensitivity) == len(sim)
    if len(h) < 80 or h[-1] < -1:
        return {m: sim for m in NEW}, None
    X = basis(h)
    coeff, _, rank, _ = np.linalg.lstsq(X, residual, rcond=None)
    assert rank == X.shape[1]
    daily = (basis(lead)[:, 2:] - X[:, 2:].mean(axis=0)) @ coeff[2:]
    offset = float(residual.mean())
    fade = np.maximum(0.0, 1.0 - lead / 25)
    changes = {
        "fade": 0.0,
        "moving": offset * np.clip(sensitivity, 0.0, 1.0),
        "local": offset,
        "cycles": offset + daily,
    }
    return {k: held * fade + (1.0 - fade) * (sim + v) for k, v in changes.items()}, offset


def generate(folder, out, d, conn, share=None):
    path = folder / (d + "-C.npz")
    receipt = load(path.with_suffix(".json"))
    assert digest(path) == receipt["array"]
    ctrl = load(folder / (d + "-base.json"))
    meta = {k: receipt[k] for k in ("issue", "water")}
    ref = load(HERE.parent / "delta_water_tags_20261230" / "paths.json")["issues"][d]["meta"]
    assert (
        ref["water"] == meta["water"]
        and meta["issue"] == ref["issue"]
        and ctrl["control"] == ref["ledger"]["L"]["digest"]
    )
    issue = meta["issue"]
    meta.update(full_h=ref["full_h"], history={}, raw=receipt["array"])
    with np.load(path) as f, np.load(folder.parent / "tags" / (d + ".npz")) as tag:
        t = f["times"]
        np.testing.assert_array_equal(t, tag["times"])
        assert list(f["sites"]) == list(tag["sites"]) == list(SITES)
        gain = (tag["plus"].astype(float) - tag["minus"].astype(float)) / 2
        warm = f["warm"]
        fields = {"base": f["future"]}
        fields.update({m: fields["base"].astype(float).copy() for m in NEW})
        if share is not None:
            from shares import METHODS

            alt = folder.parent / "heatinfluence" / (d + "-C.npz")
            previous = load(HERE.parent / "delta_heat_influence_20261230" / "results.json")["forecast"][
                "issues"
            ][d]["meta"]["runs"]["C"]
            assert digest(alt) == previous["array"]
            with np.load(alt) as g:
                np.testing.assert_array_equal(g["warm"], warm)
                np.testing.assert_array_equal(g["times"], t)
                assert list(g["sites"]) == list(SITES)
                other = g["future"]
            fields = {m: fields["base"].astype(float).copy() for m in ("base", *METHODS)}
            valid = int(ref["supported_h"] * 4)
            assert t[valid - 1] == issue + ref["supported_h"] * 3600
        for i, s in enumerate(SITES):
            past = readings(conn, s, issue - 99 * 900, issue)
            stamps = np.array(sorted(past), dtype=int)
            z = np.array([past[int(a)][0] for a in stamps])
            terms = z - warm[(stamps - issue) // 900 + 99, i]
            arrays, offset = adjust(
                (stamps - issue) / 3600,
                terms,
                z[-1] if len(z) else None,
                (t - issue) / 3600,
                fields["base"][:, i],
                gain[:, i],
            )
            meta["history"][s] = {
                "n": len(z),
                "by_issue": sum(y[1] <= issue for y in past.values()),
                "offset": offset,
                "last": max(past, default=None),
            }
            if share is not None:
                fields["moving"][:, i] = arrays["moving"]
                if offset is None:
                    continue
                p = slice(0, valid)
                forecasts, stats = share(
                    t[p] - issue, z, fields["base"][p, i], other[p, i], tag["initial"][p, i], gain[p, i]
                )
                meta["history"][s].update(stats)
                for m, v in forecasts.items():
                    fields[m][p, i] = v
            else:
                for m, v in arrays.items():
                    fields[m][:, i] = v
    assert all(np.isfinite(v).all() for v in fields.values())
    np.savez(out / (d + ".npz"), times=t, sites=SITES, **fields)
    (out / (d + ".json")).write_text(json.dumps(meta, allow_nan=False) + "\n")


def matched(report, earlier, variants=NEW):
    # Keep only station-date records with a valid measured hold. The full records
    # remain in the crossover study. Here base refers to its corrected CL run.
    for d, r in report["issues"].items():
        for band, sites in r["metrics"].items():
            r["metrics"][band] = {s: v for s, v in sites.items() if "hold" in v}
        sites = r["metrics"]["all"]
        old = earlier["records"][d]["all"]
        assert set(sites) == set(old)
        for s, v in sites.items():
            assert v["hold"] == old[s]["hold"]
            v["discount"] = old[s]["discount"]
    full = {d: r["metrics"]["all"] for d, r in report["issues"].items()}
    methods = tuple(report["common"]["all"]["equal"]) + ("discount",)
    report["regions"] = summarize(full, methods)
    report["lead"] = report.pop("common")
    assert report["lead"]["all"]["n"] == 50345
    report["stations"] = {
        s: {m: mean(r[s][m]["rmse"] for r in full.values() if s in r) for m in methods} for s in SITES
    }
    report["checks"] = {}
    for m in variants:
        vs = {x: checks(report, m, x) for x in ("base", "hold")}
        gains = [v["discount"] - v[m] for v in report["regions"]["all"]["starts"].values()]
        omission = min(sum(gains) - x for x in gains) / (len(gains) - 1)
        n = sum(x > 0 for x in gains)
        vs.update(
            discount_wins=n,
            discount_lowest_omission_gain=omission,
            passed=n >= 5 and omission > 0 and all(a["passed"] for a in vs.values()),
        )
        if "moving" in methods and variants != NEW:
            mc = checks(report, m, "moving")
            vs["moving"] = mc
            vs["passed"] = vs["passed"] and mc["wins"] >= 5 and min(mc["omissions"].values()) > 0
        report["checks"][m] = vs
    # Mean squared error = squared bias + squared RMS around that bias.
    split = {}
    for m in methods:
        rows = [v[m] for r in full.values() for v in r.values()]
        rms = mean(v["rmse"] ** 2 for v in rows)
        bias = mean(v["bias"] ** 2 for v in rows)
        split[m] = {
            "station_dates": len(rows),
            "mse": rms,
            "bias_squared": bias,
            "variation": rms - bias,
            "share": bias / rms,
        }
    report["error_breakdown"] = split
    return report


def main(folder, db):
    verify(folder.parent)
    out = folder / "contrast"
    out.mkdir(exist_ok=True)
    with closing(connect(db)) as conn:
        for d in KEYS:
            generate(folder, out, d, conn)
    with patch.object(pairing, "WINDOWS", KEYS), patch.object(pairing, "MODES", ("base", *NEW)):
        report = pairing.summary(out, db)
    matched(report, load(AGREEMENT))
    print(report["regions"]["all"]["mean"])
    print(report["error_breakdown"])
    print({m: (a["hold"]["wins"], a["discount_wins"], a["passed"]) for m, a in report["checks"].items()})
    (folder / "contrast.json").write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
