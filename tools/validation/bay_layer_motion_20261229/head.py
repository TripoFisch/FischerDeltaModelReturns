"""Estimate layer motion from a measured section mean and a remote EC contrast.

Positive velocity points inland. No velocity profile enters a fit. The layer
average is an observed driver, so this is a conditional reconstruction only.
"""
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import os
from contextlib import chdir
from observed import crossing, match
from windows import campaigns, usable


def prior(site, month, ts):
    key = month+"-"+site
    blob = (Path("cdec")/(key+".json")).read_bytes()
    record = json.loads(Path("conductance-receipts.json").read_text())[key]
    assert hashlib.sha256(blob).hexdigest() == record["sha256"]
    data = {}
    flags = Counter()
    for r in json.loads(blob):
        assert r["stationId"] == site and int(r["SENSOR_NUM"]) == 100
        assert r["units"].strip() in ("uS/cm", "US/CM")
        flag = (r["dataFlag"] or "").strip()
        flags[flag] += 1
        if flag or r["value"] is None or not 1 <= r["value"] <= 60000:
            continue
        stamp = datetime.strptime(r["date"], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
        minute = int(stamp.timestamp() / 60) + 480
        assert minute not in data
        data[minute] = float(r["value"])
    t = np.array(sorted(data))
    vals = np.r_[0., np.cumsum([data[q] for q in t])]
    a = np.searchsorted(t, ts-1500, "right")
    b = np.searchsorted(t, ts, "right")
    required = 20 if site == "MRZ" else 80
    out = np.where(b-a >= required, (vals[b]-vals[a])/np.maximum(1, b-a), np.nan)
    return out, dict(flags=dict(flags), supported=int(np.isfinite(out).sum()))


def solve(t, u, ec, h, distance, steady=False):
    # Lower-minus-mean horizontal momentum. With equal layer thickness
    # the pressure drive is a quarter of g H times the density slope.
    drag = 9.81/50**2
    drive = .25 * 9.81*h*(.00075/1500.)*ec / distance
    delta = np.full_like(u, np.nan)
    previous, stirring = 0., 0.
    for i in range(len(t)):
        if not (np.isfinite(u[i]) and np.isfinite(drive[i])):
            previous, stirring = 0., 0.
            continue
        dt = 60*(t[i]-t[i-1]) if i else 0
        if not i or not np.isfinite(delta[i-1]):
            stirring = np.sqrt(drag)*abs(u[i])
            dt = 0
        # The mixing speed decays over the turnover time of the old eddy.
        eq = np.sqrt(drag)*abs(u[i])
        stirring += (eq-stirring)*(-np.expm1(-dt*max(stirring, eq)/h))
        rate = 8*stirring/(15*h)
        # With v=u+delta solve A*v + B*abs(v)*v = D exactly for fixed u.
        # The steady control drops only the shear tendency.
        if dt or steady:
            inv = 0. if steady else 1./dt
            a, b = inv+rate, drag/h
            d = drive[i]+inv*previous+a*u[i]
            previous = 2*d/max(1e-12, a+np.sqrt(a*a+4*b*abs(d))) - u[i]
        delta[i] = previous
    return delta


def assess(name, month, t, x, h, counts):
    pair = x
    u = pair.mean(1)
    m, mr = prior("MRZ", month, t)
    a, ma = prior("MAL", month, t)
    counts[month+"-"+name] = dict(MRZ=mr, MAL=ma, thickness=h)
    ec = m-a
    delta = {"mean": np.zeros_like(u), "no_pressure": solve(t, u, 0*ec, h, 30000),
             "static": solve(t, u, ec, h, 30000, True)}
    for distance in (20, 30, 40):
        delta["km"+str(distance)] = solve(t, u, ec, h, distance*1000)
    ok = np.isfinite(u+ec)
    assert all(np.isfinite(z[ok]).all() for z in delta.values())
    blocks = np.split(np.arange(len(t)), np.searchsorted(t, [t[0]+20160]))
    usable = []
    for i, sl in enumerate(blocks):
        usable.append(ok[sl].mean() >= .8)
    counts[month+"-"+name]["coverage"] = [float(ok[g].mean()) for g in blocks]
    if not all(usable):
        return []
    table = []
    for i, sl in enumerate(blocks):
        keep = ok[sl]
        actual = np.where(keep[:,None], pair[sl], np.nan)
        slack = keep & (abs(u[sl]) < .05)
        shear = .5*(actual[:,0]-actual[:,1])
        moves = {}
        for method, y in delta.items():
            yp = y[sl]
            estimate = np.where(keep[:,None], np.column_stack([u[sl]+yp,u[sl]-yp]), np.nan)
            assert np.nanmax(abs(estimate.mean(1)-u[sl])) < 1e-12
            row = dict(site=name, month=month, half=i+1, law=method, n=int(keep.sum()),
                       rmse=np.sqrt(np.mean((actual[keep]-estimate[keep])**2)),
                       slack_n=int(slack.sum()), slack_actual=np.mean(shear[slack]) if slack.any() else np.nan,
                       slack_pred=np.mean(yp[slack]) if slack.any() else np.nan,
                       ec=float(np.mean(ec[sl][keep])))
            table.append(row)
            moves[method] = (row, [crossing(t[sl], series) for series in estimate.T])
        actual_turns = [crossing(t[sl], series) for series in actual.T]
        for direction in ("flood", "ebb"):
            refs = sum(len(ref[direction]) for ref in actual_turns)
            # Each measured layer turn must match a unique same-direction
            # turn in each model. Never assign a zero error to an unmatched turn.
            def matched(center, parts):
                rows = match(t[sl], center, parts)
                return [row for row in rows if keep[max(0, np.searchsorted(t[sl], min(row))-1):
                                                   np.searchsorted(t[sl], max(row))+1].all()]

            matrix = []
            for j, ref in enumerate(actual_turns):
                matrix.extend(matched(ref[direction], [x[j][direction] for _, x in moves.values()]))
            for ix, (row, events) in enumerate(moves.values()):
                row[direction+"_n"] = refs
                row[direction+"_matched"] = sum(len(matched(ref[direction],
                    [events[j][direction]])) for j, ref in enumerate(actual_turns))
                row[direction+"_common"] = len(matrix)
                row[direction+"_mae"] = np.mean([abs(x[0]-x[ix+1]) for x in matrix]) if matrix else np.nan
    return table


def main():
    rows, counts = [], {}
    with chdir(Path(os.environ["ST"])/"out"):
        data = list(campaigns())
    for key, q in data:
        if key.endswith("2022-05"):
            continue
        if key.startswith("NYH"):
            counts[key] = "No same-period gradient in this study"
            continue
        if not usable(q):
            counts[key] = "Insufficient bin coverage"
            continue
        site, month = (key, "2013-08") if key.startswith("SFB") else key.split("-",1)
        t = np.r_[q["fit"][0], q["test"][0]]
        x = np.vstack([q["fit"][1], q["test"][1]])
        rows += assess(site, month, t, x, q["height_m"], counts)
    Path("head-support.json").write_text(json.dumps(counts,indent=2)+"\n")
    df = pd.DataFrame(rows)
    assert len(df) and np.isfinite(df.rmse).all()
    df.to_csv("head-field.csv", index=False, float_format="%.10g")
    summary = df.groupby(["half","law"])[["rmse","flood_mae","ebb_mae","slack_actual","slack_pred"]].mean()
    summary.to_csv("head-average.csv", float_format="%.10g")
    print(summary.round(5))


if __name__ == "__main__":
    main()
