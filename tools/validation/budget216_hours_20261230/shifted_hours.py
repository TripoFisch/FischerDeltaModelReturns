"""Out-of-schedule timing and prior-scale sensitivity on fresh issue hours."""

from __future__ import annotations

import json
import sys
from contextlib import closing
from pathlib import Path

import numpy as np
from actual_hold import ORIGIN, SITES, STEP, fallback, sources, verifying
from arrival_cases import prepare, score
from challenge import instability
from clock_trials import summary
from ledger_cases import receipt
from peak_clock import clocks_for, crest, packet
from receipts import save
from source_case import connect, frame, issues, load_window
from support_gate import FIXED, direct

BASE = (
    Path(__file__).resolve().parents[1]
    / "budget216_curvature_20261230"
    / "results.json"
)
WINDOWS = (12, 24, 48)
TIMES = (6, 12, 18)
MODES = ("short", "original", "long")


def active(q, h, travel_h):
    block = q[-4 * h :].reshape(4, h)
    if np.any(np.isfinite(block).sum(axis=1) < 0.75 * h):
        return False
    y = np.nanmean(block, axis=1)
    if y[-1] - y[0] <= 0.05 * max(abs(y)):
        return False
    duration = h / 4
    a, b, _ = np.polyfit(duration * np.arange(-3.5, 0.5), y, 2)
    return bool(a < -1.0e-12 and -duration / 2 <= -b / (2 * a) < travel_h)


def test_issue(name, t, q, route, feed):
    history = {
        u: q[u][: ORIGIN - 3].copy() for u in (route["target"], *route["dist_m"])
    }
    ctl, _ = direct(name, route, t, 1, history, feed, FIXED)
    anchor = fallback(feed, t, history[route["target"]])
    pred = {"hold": np.full(96, anchor.held), "fixed": ctl[:96]}
    sources_branch = {}
    meta = {}
    data = None
    for mode, width in zip(MODES, WINDOWS, strict=True):
        triggered = {
            u: active(history[u], width, m / 3600) for u, m in route["dist_m"].items()
        }
        for u, v in triggered.items():
            if width == 24 and v != (
                crest(history[u], route["dist_m"][u] / 3600)[0] > 0
            ):
                raise ArithmeticError("Prior criteria mismatch")
        enabled = [k for k, v in triggered.items() if v]
        sources_branch[mode] = enabled
        if not enabled:
            pred[mode] = ctl[:96]
            continue
        if data is None:
            p = prepare(name, route, {u: v[::4] for u, v in history.items()}, 1)
            data = packet(p, history)
        value, proof = clocks_for(
            data,
            anchor,
            {k: {"combined" if v else "unit": 1.0} for k, v in triggered.items()},
            ctl,
        )
        meta[mode] = proof
        pred[mode] = value[:96]
    y = verifying(q[route["target"]], anchor.width)[:96]
    if len(y) < 96:
        raise ValueError("Partial day")
    table = {}
    for mode, z in pred.items():
        if not np.isfinite(z[np.isfinite(y)]).all():
            raise ValueError("Support mismatch")
        result = score(y, z)
        result["sensitivity"] = instability(y, pred["hold"], z)
        table[mode] = {"first": result}
    return {"metrics": table, "branches": sources_branch, "ledger": meta}


def pool(rows):
    usable = {d: v for d, v in rows.items() if v["metrics"]["hold"]["first"]["n"]}
    if not usable:
        return {"origins": len(rows), "valid": 0}
    stats = summary(usable, "first")
    for k in MODES:
        values = [
            r["metrics"][k]["first"]["rmse"] - r["metrics"]["fixed"]["first"]["rmse"]
            for r in usable.values()
        ]
        stats[k].update(
            favorable=sum(z < -1e-8 for z in values),
            adverse=sum(z > 1e-8 for z in values),
            switches=sum(bool(r["branches"][k]) for r in usable.values()),
            worst=max(values),
        )
    return {"origins": len(rows), "valid": len(usable), "scores": stats}


def study(path):
    earlier = json.loads(BASE.read_bytes())["origins"]
    routes = receipt()
    feeds = sources()
    rows = {k: {} for k in SITES}
    with closing(connect(Path(path))) as db:
        blocks = {
            d: frame(load_window(db, d, receipt=routes), t, STEP)
            for d, t in issues().items()
        }
    # Positive controls precede and stay out of the new scoring panel.
    verified = 0
    for site, v in earlier.items():
        for key, z in v.items():
            if not any(q[0] > 0 for q in z["source"]["branches"].values()):
                continue
            d, i = key.split("/")
            q = {k: a[96 * int(i) :] for k, a in blocks[d].items()}
            e = test_issue(
                site,
                issues()[d] + 86400 * int(i),
                q,
                routes["network"]["routes"][site],
                feeds[SITES[site]],
            )
            if "first" in z["scores"] and not np.isclose(
                e["metrics"]["original"]["first"]["rmse"],
                z["scores"]["first"]["peak_joint"],
                rtol=1e-8,
            ):
                raise ArithmeticError("Earlier matched control")
            verified += 1
    for d, t in issues().items():
        for i in range(13):
            for h in TIMES:
                off = 96 * i + 4 * h
                q = {k: v[off:] for k, v in blocks[d].items()}
                for site, code in SITES.items():
                    e = test_issue(
                        site,
                        t + off * STEP,
                        q,
                        routes["network"]["routes"][site],
                        feeds[code],
                    )
                    rows[site][f"{d}/{i}/{h}"] = e
    combined = {}
    for site, v in rows.items():
        combined[site] = {
            "all": pool(v),
            "earlier": pool({k: x for k, x in v.items() if not k.startswith("11-19/")}),
            "hours": {
                str(h): pool({k: x for k, x in v.items() if k.endswith("/" + str(h))})
                for h in TIMES
            },
            "panels": {
                d: pool({k: x for k, x in v.items() if k.startswith(d + "/")})
                for d in issues()
            },
        }
    verdict = {}
    for k in MODES:
        passes = []
        failures = []
        for s, g in combined.items():
            y = g["all"]["scores"]
            if any(y[k][m] >= y["fixed"][m] for m in ("rmse", "mae")):
                failures.append([s, "all"])
            for h, b in g["hours"].items():
                x = b["scores"]
                if any(x[k][m] > 1.01 * x["fixed"][m] + 0.01 for m in ("rmse", "mae")):
                    failures.append([s, h])
            wins = sum(
                d != "11-19"
                and z["scores"][k]["rmse"] < z["scores"]["fixed"]["rmse"] - 1e-8
                for d, z in g["panels"].items()
            )
            passes.append(int(wins))
        verdict[k] = {
            "earlier_panels": passes,
            "loss": failures,
            "pass": min(passes) >= 3 and not failures,
        }
    return {"controls": verified, "gates": verdict, "scores": combined, "rows": rows}


if __name__ == "__main__":
    item = study(sys.argv[1])
    save(item, sys.argv[2])
    print(item["controls"], item["gates"])
    for s, r in item["scores"].items():
        for key in ("all", "earlier"):
            block = r[key]
            print(
                s,
                key,
                block["valid"],
                [
                    (
                        k,
                        round(float(v["rmse"]), 3),
                        round(float(v["mae"]), 3),
                        v.get("favorable"),
                        v.get("adverse"),
                    )
                    for k, v in block["scores"].items()
                ],
            )
