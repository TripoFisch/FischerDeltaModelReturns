"""Independent hourly tests using historical gauge records through the cutoff only."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tarfile

import numpy as np

import sea

HERE = Path(__file__).resolve().parent
H = 3600
DAY = 24*H
ARCHIVE = HERE.parent/"martinez_filtering"
METHODS = ("last","mean","repeat","harmonic")
BANDS = {"full":(0,337),"first72":(0,73),"middle":(73,169),"late":(169,337)}


def stamp(t):
    return datetime.fromtimestamp(int(t),timezone.utc).isoformat()


def archive():
    receipt = json.loads((ARCHIVE/"evidence-manifest.json").read_bytes())
    tar = ARCHIVE/"evidence.tar.gz"
    assert hashlib.sha256(tar.read_bytes()).hexdigest()==receipt["archive"]["sha256"]
    with tarfile.open(tar) as z:
        name = "quality-decisions.json"
        raw = z.extractfile(name).read()
        assert hashlib.sha256(raw).hexdigest()==receipt["members"][name]["sha256"]
    d = json.loads(raw)["variants"]["hourly_range_only"]
    assert d["cadence_s"]==3600
    obs = {}
    for r in d["rows"]:
        if r["hard_check"]!="range_pass":
            continue
        tt = r["utc"]
        assert not str(r["source_flag"] or "").strip() and tt%H==0 and tt not in obs
        obs[tt] = r["source_value"]
    return obs,receipt["archive"]["sha256"]


def history(measurements, start, max_gap=None):
    # Never fill a gap from a value after the issue. Use range-checked
    # measurements, not the archive's two-sided quality/infilling decisions.
    times = start + np.arange(-167,1)*H
    values = np.array([measurements.get(int(t),np.nan) for t in times])
    good = np.flatnonzero(np.isfinite(values))
    if len(good)<.9*168 or good[-1]!=167:
        return None
    if max_gap is not None and np.diff(good).max()>max_gap:
        return None
    return np.interp(np.arange(len(values)),good,values[good]),len(good)


def predict(origin, history_values, target):
    assert origin%300==0 and np.all(target>origin) and np.all((target-origin)%300==0)
    count = int((target.max()-origin)//300)
    times = origin + 300*np.arange(-167*12,1)
    fine = history_values[(times-times[0])//H]
    offsets = (target-origin)//300-1
    future = origin+300*np.arange(1,count+1)
    # Station monitors need not report on the UTC hour. Fit in local phase.
    shift = origin%H
    result = {k:sea.forecast(times-shift,fine,future-shift,k)[offsets] for k in ("repeat","harmonic")}
    result["last"] = np.full(len(target),history_values[-1])
    result["mean"] = np.full(len(target),history_values[-25:].mean())
    return result


def score(rows, methods=METHODS):
    out = {"n":len(rows),"unique":len({r["t"] for r in rows})}
    if rows:
        for k in methods:
            e = np.array([r[k]-r["obs"] for r in rows])
            out[k] = dict(bias=float(e.mean()),mae=float(np.abs(e).mean()),rms=float(np.sqrt((e*e).mean())))
    return out


def bands(rows, groups=BANDS, methods=METHODS):
    return {k:score([r for r in rows if a<=r["lead"]<b],methods) for k,(a,b) in groups.items()}


def evaluate():
    observations,digest = archive()
    start = ((min(observations)+DAY-1)//DAY+7)*DAY
    end = max(observations)-14*DAY
    all_rows, by_issue, missing = [],{},[]
    for issue in range(start,end+1,DAY):
        hist = history(observations,issue)
        if hist is None:
            missing.append(stamp(issue))
            continue
        x,n = hist
        targets = np.array([t for t in range(issue+H,issue+14*DAY+1,H) if t in observations])
        if len(targets)==0:
            missing.append(stamp(issue))
            continue
        estimates = predict(issue,x,targets)
        rows = [{"t":int(t),"origin":issue,"lead":int((t-issue)//H),"obs":observations[t],
                 **{k:float(v[i]) for k,v in estimates.items()}} for i,t in enumerate(targets)]
        by_issue[stamp(issue)] = dict(history=n,scores=bands(rows))
        all_rows.extend(rows)
    midpoint = (start+end)//2
    counts = {m:sum(v["scores"]["full"][m]["rms"]>v["scores"]["full"]["mean"]["rms"]
                    for v in by_issue.values()) for m in ("repeat","harmonic")}
    return dict(archive=digest, hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                for p in (Path(__file__),Path(sea.__file__))},begin=stamp(min(observations)),
                end=stamp(max(observations)),available=len(observations),scores=bands(all_rows),
                days=bands(all_rows,{str(i+1):(i*24+1,(i+1)*24+1) for i in range(14)}),
                early=bands([r for r in all_rows if r["origin"]<=midpoint]),
                late=bands([r for r in all_rows if r["origin"]>midpoint]),
                skipped=missing,worse_than_mean=counts,issues=by_issue)


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,allow_nan=False))
