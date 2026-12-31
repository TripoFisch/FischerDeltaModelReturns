"""Score the two locked buoy vector predictions without replacing any observation."""
import argparse
import json
from pathlib import Path
import time

import numpy as np

from observe import BUOYS, check_archive, digest, require, save

ANCHOR = 1798696800  # 2026-12-31T06:00Z
HOUR = 3600
SWITCH = ANCHOR + 45*HOUR
END = ANCHOR + 336*HOUR
ARMS = ("control", "direct", "connected", "source_gfs")
HEIGHTS = ("WSPD10", "WSPD")
CLOCK = ANCHOR + np.arange(337)*HOUR


def read(path):
    return json.loads(path.read_bytes())


def locked(study, trial):
    """Reject late launches, edited fields and a different verifier."""
    receipt = read(study/"weather-lock.json")
    require(receipt["anchor"] == ANCHOR and receipt["frozen_at"] < ANCHOR, "late trial")
    for name in ("score.py","observe.py"):
        require(digest((study/name).read_bytes()) == receipt["code"][name], "changed verifier")
    payload = trial/"station-forecast.json"
    require(digest(payload.read_bytes()) == receipt["sites_sha256"], "changed forecast")
    f = read(payload)
    require(f["anchor"] == ANCHOR and f["last_native"] == SWITCH, "epoch")
    np.testing.assert_array_equal(f["hours"], CLOCK)
    require(sorted(f["points"]) == list(BUOYS), "station set")
    require(f["persisted_at"] <= receipt["frozen_at"], "late persistence")
    for site in BUOYS:
        p = f["points"][site]
        require(0 <= p["offset_m"] <= 5000. and p["measured"] <= f["persisted_at"],
                "invalid persistence or offset")
        require(sorted(p["forecast"]) == sorted(ARMS), "changed arms")
        for v in p["forecast"].values():
            require(np.shape(v) == (337, 2) and np.isfinite(v).all(), "missing prediction")
    return receipt, f


def ledger(station, snapshots, level):
    """Retain first complete same-vintage vector, then list genuine revisions."""
    accepted, revisions, latest, invalid = {}, [], {}, set()
    for at, obs in snapshots:
        for t, row in obs[station].items():
            if not ANCHOR < t <= min(at, END):
                continue
            if level not in row or "WDIR" not in row:
                invalid.add(t)
                continue
            data = (row[level], row["WDIR"])
            if t not in accepted:
                accepted[t] = dict(speed=data[0], bearing=data[1], saved_at=at)
            elif latest[t] != data:
                revisions.append(dict(t=t, saved_at=at, old=latest[t], revised=data))
            latest[t] = data
    return accepted, revisions, sorted(invalid)


def vector(speed, bearing):
    """NDBC gives the true clockwise bearing *from* which the wind blows."""
    speed = np.asarray(speed, float)
    angle = np.radians(bearing)
    return np.column_stack((-speed*np.sin(angle), -speed*np.cos(angle)))


def meteorological(v):
    return np.arctan2(-v[:,0], -v[:,1])


def summary(obs, candidates):
    speed = np.linalg.norm(obs, axis=1)
    moving = speed > 1.+1.e-12
    for v in candidates.values():
        moving &= np.linalg.norm(v, axis=1) > 1.+1.e-12
    results = {}
    for k, v in candidates.items():
        diff = np.linalg.norm(v, axis=1)-speed
        angles = np.angle(np.exp(1j*(meteorological(v)-meteorological(obs))))[moving]
        mean = np.mean(np.exp(1j*angles)) if len(angles) else 0.
        results[k] = dict(
            speed_bias_m_s=float(diff.mean()), speed_rmse_m_s=float(np.sqrt(np.mean(diff**2))),
            vector_rmse_m_s=float(np.sqrt(np.mean(np.sum((obs-v)**2,axis=1)))),
            bearing_mae_deg=float(np.degrees(np.mean(abs(angles)))) if len(angles) else None,
            clockwise_bias_deg=float(np.degrees(np.angle(mean))) if abs(mean)>1.e-12 else None)
    return dict(direction_count=int(moving.sum()), low_speed_excluded=int((~moving).sum()),
                results=results)


def pairs(point, records, level, a, b, hourly, latest):
    times = sorted(t for t in records if a < t <= b and (not hourly or not (t-ANCHOR)%HOUR))
    measured = dict(samples=len(times), reporting_hours=len({(t-ANCHOR-1)//HOUR for t in times}),
                    expected_hours=(b-a)//HOUR, elapsed_hours=max(0,(min(b,latest)-a)//HOUR))
    if not times:
        return measured
    obs = vector(np.array([records[t]["speed"] for t in times]),
                 np.array([records[t]["bearing"] for t in times]))
    # Only forecasts are interpolated. Use components so north stays north at wrap.
    estimates = {k:np.column_stack([np.interp(times,CLOCK,v) for v in np.asarray(f).T])
                 for k, f in point["forecast"].items()}
    baseline = point["persistence"]
    estimates["persistence"] = np.broadcast_to(vector(baseline[level], baseline["WDIR"]), obs.shape)
    return dict(**measured, **summary(obs, estimates))


def evaluate(point, records, level, latest):
    periods = {"native":(ANCHOR, SWITCH), "changed":(SWITCH, END)}
    result = {key:{label:pairs(point, records, level, a, b, key=="hourly", latest)
                   for label,(a,b) in periods.items()}
              for key in ("hourly", "actual_times")}
    # A launch day can straddle the transition. Explicitly partition its samples.
    result["days"] = {}
    for d in range(14):
        t = ANCHOR + 24*d*HOUR
        result["days"][d+1] = {label:pairs(point, records, level, max(a,t), min(b,t+24*HOUR),
                                            True, latest)
                                for label,(a,b) in periods.items() if t < b and t+24*HOUR > a}
    return result


def decision(report, last):
    table = [report[site]["WSPD10"]["hourly"]["changed"] for site in BUOYS]
    if last < END:
        return dict(status="pending", needed_through=END)
    if any(min(v["samples"], v.get("direction_count", 0)) < .8*v["expected_hours"] for v in table):
        return dict(status="incomplete")
    # A single matched issue is a sign check. Future issues are required for promotion.
    outcome = {}
    for arm in ("direct", "connected"):
        outcome[arm] = all(t["results"][arm][m] < t["results"]["control"][m]
                           for t in table for m in ("vector_rmse_m_s", "bearing_mae_deg"))
    return dict(status="single issue only", lower_both_metrics_both_sites=outcome)


def score(trial, collection, output):
    study = Path(__file__).parent
    receipt, forecast = locked(study, trial)
    files = sorted(collection.glob("*/observed.json"))
    require(files and (collection/"initial"/"observed.json") in files, "missing archive")
    now = int(np.ceil(time.time()))
    events, stamps = [], []
    for f in files:
        metadata, records = check_archive(f.parent)
        require(metadata["saved_at"] <= now, "future data")
        require(metadata["code"] == receipt["code"]["observe.py"], "changed capture")
        if f.parent.name == "initial":
            require(digest(f.read_bytes()) == forecast["prior"], "wrong baseline")
        events.append((metadata["saved_at"],records))
        stamps.append(dict(path=f.parent.name, digest=digest(f.read_bytes()),
                           acquired=metadata["saved_at"], gps=metadata.get("aoml")))
    require(len({t for t,_ in events}) == len(events), "ambiguous order")
    events.sort(key=lambda x:x[0])
    last = events[-1][0]
    report, log = {}, {}
    for site in BUOYS:
        report[site], log[site] = {}, {}
        point = forecast["points"][site]
        for level in HEIGHTS:
            accepted, changes, missing = ledger(site,events,level)
            comparisons = evaluate(point,accepted,level,last)
            comparisons.update(incomplete_present=len(missing), revisions=len(changes),
                               reference_m=10. if level=="WSPD10" else point["station"][2])
            report[site][level] = comparisons
            log[site][level] = dict(first=accepted, revisions=changes, incomplete=missing)
    result = dict(scored_at=now, last_capture=last, sources=stamps, stations=report,
                  sites_sha256=receipt["sites_sha256"], decision=decision(report,last))
    output.mkdir(mode=0o700, exist_ok=False)
    save(output/"ledger.json", log)
    save(output/"result.json", result)
    print(result["decision"])
    for site in BUOYS:
        print(site, report[site]["WSPD10"]["hourly"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("trial", "snapshots", "output"):
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    score(args.trial, args.snapshots, args.output)
