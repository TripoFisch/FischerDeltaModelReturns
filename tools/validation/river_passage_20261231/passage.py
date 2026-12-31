"""Test stable pulse propagation, observed in-transit events and tidal reversal."""
import argparse
from collections import Counter
from contextlib import ExitStack, closing
import hashlib
import json
from pathlib import Path
import zlib

import numpy as np
from fdmr_runner import baselines, contest
from memory import smooth
from predict import archive
from travel import PAIRS, interpolate, series, transfer, translate


def truncate(db, row, site, kind, data):
    state, recorded, pub = db.execute(
        "SELECT state,recorded,published FROM baseline_snapshots b JOIN points p ON p.id=b.point "
        "JOIN cycles USING(cycle,kind) JOIN publication_receipts USING(cycle,kind) "
        "WHERE cycle=? AND kind=? AND site=? AND parameter='discharge' AND reach=?",
        (row["issue"], kind, site, row["reach"])).fetchone()
    state = json.loads(state)
    assert pub == row["pub"] and archive(state, row["issue"], recorded, pub) is not None
    raw = json.loads(zlib.decompress(bytes.fromhex(state["history_zlib_hex"])))["rows"]
    dates = np.array([r[3] <= row["issue"] for r in raw])
    t, y = data[0][dates], data[1][dates]
    if len(t) < 100 or t[0] > -168 or t[-1] < -6:
        return None
    return t, y, *data[2:]


def increments(up, dn, hours):
    u, d = [interpolate(t, y, hours) for t, y, _, _ in (up, dn)]
    x, y = u[6:] - u[:-6], d[6:] - d[:-6]
    corr = []
    for delay in range(73):
        a, b = x[:len(x)-delay], y[delay:]
        use = np.isfinite(a) & np.isfinite(b)
        c = -2.
        if use.sum() >= 100:
            a, b = a[use] - a[use].mean(), b[use] - b[use].mean()
            v = np.linalg.norm(a) * np.linalg.norm(b)
            if v > 0:
                c = np.dot(a,b) / v
        corr.append(c)
    lag = int(np.argmax(corr))
    if lag and corr[lag] > .5 and corr[0] > -2 and corr[lag] > corr[0]:
        return lag
    return None


def shifted(up, down, hours, native, fit):
    strength, delay, gain = fit
    historic = np.minimum(hours - delay, up[0][-1])
    before = interpolate(up[0], up[1], np.array([-delay]))[0]
    signal = interpolate(up[0], up[1], historic)
    forecast = down[3][0] + gain * (signal - before)
    weight = strength**2 * np.exp(-hours / delay)
    return np.where(np.isfinite(forecast), native + weight*(forecast-native), native)


def tidal(down):
    t, y, targets, signal = down
    select = t >= -21*24
    t, y = t[select], y[select]
    change = np.sign(y[y != 0])
    if np.count_nonzero(np.diff(change)) < 4:
        return None
    fit = baselines.fit_tide(np.rint(t*3600).astype(np.int64), y, 0)
    if fit is None:
        return None
    measured = baselines.harmonics(targets * 3600) @ fit[0]
    existing = signal - smooth(targets, signal)
    delta = measured - existing
    return signal + delta - delta[0]


def variations(up, down, row):
    native = np.asarray(row["forecast"]["issued"])
    hours = (np.array(row["targets"]) - row["issue"]) / 3600
    ans = dict.fromkeys(("stable","transit","tidal"),native)
    supported = []
    if up is None or down is None:
        return ans, supported
    assert np.array_equal(native, np.interp(hours,down[2],down[3]))
    fit = transfer(up,down)
    if fit:
        a = increments(up,down,np.arange(-480,-240))
        b = increments(up,down,np.arange(-240,0))
        if a and b and abs(a-b) <= max(2., (a+b)/8):
            ans["stable"] = translate(up,down,hours,native,fit)["lag"]
            supported.append("stable")
        ans["transit"] = shifted(up,down,hours,native,fit)
        if not np.array_equal(ans["transit"],native):
            supported.append("transit")
    alternate = tidal(down)
    if alternate is not None:
        ans["tidal"] = np.interp(hours,down[2],alternate)
        supported.append("tidal")
    return ans, supported


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('ledger',type=Path)
    p.add_argument('paired',type=Path)
    p.add_argument('destination',type=Path)
    args = p.parse_args()
    args.destination.mkdir()
    with ExitStack() as stack:
        files, counts, dbs = {}, {}, {}
        for name in ("capture","strict"):
            files[name] = stack.enter_context((args.destination/(name+'.jsonl')).open('x'))
            counts[name] = Counter()
        for line in args.paired.read_text().splitlines():
            row = json.loads(line)
            region = row["region"]
            if region not in dbs:
                dbs[region] = stack.enter_context(closing(contest._read_only(args.ledger/(region+'.sqlite'))))
            db = dbs[region]
            kind = "live:ours" if row["reach"]=="delta" else "live"
            sites = [PAIRS[row["site"]], row["site"]]
            pair = [series(db,row,x,kind) for x in sites]
            assert all(x is not None for x in pair)
            for name in ("capture","strict"):
                on = pair if name=="capture" else [truncate(db,row,x,kind,d) for x,d in zip(sites,pair)]
                predictions, eligible = variations(*on, row)
                forecast = {k:v for k,v in row["forecast"].items() if k in ("issued","hold","DSM2")}
                forecast.update({k:v.tolist() for k,v in predictions.items()})
                result = dict(row, forecast=forecast, supported=eligible)
                if name=="strict":
                    # Do not use thresholds that depend on measurements fetched after nominal issue.
                    history = on[1]
                    result["limits"] = np.quantile(history[1],[.10,.90]).tolist() if history else [-1e50,1e50]
                counts[name][region+" all"] += 1
                for k in eligible:
                    counts[name][region+' '+k] += 1
                files[name].write(json.dumps(result,separators=(",",":"), allow_nan=False)+"\n")
    for name in counts:
        print(name,counts[name],hashlib.sha256((args.destination/(name+'.jsonl')).read_bytes()).hexdigest())


if __name__=="__main__":
    main()
