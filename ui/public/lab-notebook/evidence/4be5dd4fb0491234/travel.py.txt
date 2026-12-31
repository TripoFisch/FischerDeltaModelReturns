"""Use only time-aligned publication snapshots to carry an upstream hydrograph downstream."""
import argparse
from collections import Counter
import json
from pathlib import Path
import hashlib

import numpy as np
from fdmr_runner import contest
from predict import archive

PAIRS = {"11389500": "11377100", "11390500": "11389500", "11425500": "11390500",
         "11447650": "11425500", "11452500": "11451800", "FSB": "GRL",
         "11274550": "11274000", "11303500": "11274550", "GES": "SDC",
         "megen.maas": "venlo", "hagestein.boven": "driel.boven", "01389500": "01381900"}


def series(db, row, site, kind):
    q = db.execute(
        "SELECT point,state,recorded,published FROM baseline_snapshots b JOIN points p ON p.id=b.point "
        "JOIN cycles USING(cycle,kind) JOIN publication_receipts USING(cycle,kind) "
        "WHERE cycle=? AND kind=? AND site=? AND parameter='discharge' AND reach=?",
        (row["issue"], kind, site, row["reach"])).fetchall()
    if len(q) != 1:
        return None
    pid, data, recorded, pub = q[0]
    assert pub == row["pub"]
    state = json.loads(data)
    if state["unit"] != "m3/s":
        return None
    past = archive(state, row["issue"], recorded, pub)
    if past is None:
        return None
    values = db.execute(
        "SELECT t,value FROM predictions WHERE cycle=? AND kind=? AND point=? ORDER BY t",
        (row["issue"], kind, pid)).fetchall()
    if not values or values[0][0] != row["issue"]:
        return None
    target = (np.array([v[0] for v in values]) - row["issue"]) / 3600
    return *past, target, np.array([q for _, q in values])


def interpolate(t, y, query):
    estimates = np.interp(query, t, y, left=np.nan, right=np.nan)
    index = np.searchsorted(t, query).clip(1, len(t) - 1)
    bad = (t[index] - t[index - 1] > 2) & (t[index] > query) & (t[index - 1] < query)
    estimates[bad] = np.nan
    return estimates


def transfer(up, down):
    # Correlate six-hour increments to reduce quantisation effects at slow flows.
    grid = np.arange(-504, 1)
    u, d = [interpolate(t, y, grid) for t, y, _, _ in (up, down)]
    u, d = u[6:] - u[:-6], d[6:] - d[:-6]
    best = None
    for lag in range(1, 73):
        left, right = u[:-lag], d[lag:]
        valid = np.isfinite(left) & np.isfinite(right)
        if valid.sum() < 144:
            continue
        x = left[valid] - np.mean(left[valid])
        y = right[valid] - np.mean(right[valid])
        if np.dot(x, x) <= 0 or np.dot(y, y) <= 0:
            continue
        corr = float(np.dot(x, y) / np.sqrt(np.dot(x, x) * np.dot(y, y)))
        if corr > .2 and (not best or corr > best[0]):
            best = corr, lag, float(np.clip(np.dot(x, y) / np.dot(x, x), 0, 3))
    return best


def translate(up, down, h, native, fit):
    corr, lag, gain = fit
    t, observed, forecast_t, forecast = up
    anchor = float(down[3][0])
    def signal(q):
        prior = interpolate(t, observed, q)
        return np.where(q < 0, prior, np.interp(q, forecast_t, forecast, right=np.nan))
    def delayed(tau):
        old = signal(np.array([-tau]))[0]
        future = signal(h - tau)
        projected = anchor + gain * (future - old)
        weight = corr**2 * np.exp(-h / tau)
        return np.where(np.isfinite(projected), native + weight * (projected - native), native)
    lower, upper = np.quantile(observed, [.1, .9])
    multiplier = 2/3 if observed[-1] > upper else 1.5 if observed[-1] < lower else 1
    return {"lag": delayed(lag), "spread": np.mean([delayed(x*lag) for x in np.linspace(.5, 1.5, 7)], axis=0),
            "celerity": delayed(multiplier*lag)}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("ledger", type=Path)
    p.add_argument("frozen", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    audit = Counter()
    dbs = {}
    with args.output.open("x") as f:
        for line in args.frozen.read_text().splitlines():
            row = json.loads(line)
            if row["param"] != "discharge" or row["site"] not in PAIRS:
                continue
            area = row["region"]
            kind = "live:ours" if row["reach"] == "delta" else "live"
            if area not in dbs:
                dbs[area] = contest._read_only(args.ledger / (area + ".sqlite"))
            db = dbs[area]
            up = series(db, row, PAIRS[row["site"]], kind)
            down = series(db, row, row["site"], kind)
            if up is None or down is None:
                audit["noCoincidentCapture"] += 1
                continue
            fit = transfer(up, down)
            raw = np.array(row["forecast"]["issued"])
            h = (np.array(row["targets"]) - row["issue"]) / 3600
            alternatives = translate(up, down, h, raw, fit) if fit else dict.fromkeys(("lag","spread","celerity"),raw)
            audit["accepted" if fit else "unsupported"] += 1
            row["forecast"] = {k: v for k,v in row["forecast"].items() if k in ("hold", "issued", "DSM2")}
            row["forecast"].update({k: v.tolist() for k,v in alternatives.items()})
            row.update(upstream=PAIRS[row["site"]], fit=fit, analogs=0)
            f.write(json.dumps(row, allow_nan=False, separators=(",", ":"))+"\n")
    for db in dbs.values():
        db.close()
    print(dict(audit), hashlib.sha256(args.output.read_bytes()).hexdigest())
