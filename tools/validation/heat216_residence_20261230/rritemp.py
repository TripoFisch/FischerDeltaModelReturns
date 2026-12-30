"""Provisional temperature verification at RRI. Preserve all paired observations."""

import json
import os
from contextlib import closing
from pathlib import Path

import harbortrend
import numpy as np
from pondchannels import (
    ARCHIVE,
    KEYS,
    ROOT,
    THERMAL,
    connect,
    digest,
    expanded,
    get,
    matched,
)
from thermfront import donor_indices, evaluate, forecast

SITE = "RRI"


def components(times, issue, error):
    b = (times - issue - 1) // 86400
    mean = 0.0
    variance = 0.0
    for j in np.unique(b):
        v = error[b == j]
        mean += len(v) * v.mean() ** 2
        variance += np.sum((v - v.mean()) ** 2)
    sse = error @ error
    assert np.isclose(sse, mean + variance)
    return {"sse": float(sse), "daily": float(mean), "variation": float(variance)}


def screening(times, temp):
    inj = (np.diff(times) == 900) & (abs(np.diff(temp)) > 2.0)
    enclosed = inj[:-1] & inj[1:] & (abs(temp[2:] - temp[:-2]) <= 0.1)
    record = dict(zip(times, temp, strict=True))
    hourly = [x - record[t - 3600] for t, x in record.items() if t - 3600 in record]
    return {
        "quarter_jumps": int(inj.sum()),
        "spikes": int(enclosed.sum()),
        "hourly": len(hourly),
        "hour_jumps": sum(int(abs(t) > 2.0) for t in hourly),
    }


def clockcheck(db, issue, recent):
    fetched = {
        t: ft
        for t, ft in db.execute(
            """
    SELECT o.t,o.fetched_at FROM obs o JOIN series s ON s.id=o.series_id
    WHERE s.source='cdec' AND s.site=? AND s.parameter=?
    AND o.t>? AND o.t<=?""",
            (SITE, THERMAL, issue - 86400, issue),
        )
        if t in recent
    }
    assert fetched.keys() == recent.keys()
    return {
        "n": len(fetched),
        "by_issue": sum(int(t is not None and t <= issue) for t in fetched.values()),
        "missing": sum(int(t is None) for t in fetched.values()),
    }


def run():
    u = Path(os.environ["U"])
    src = Path(os.environ["REF"])
    assert digest(src) == ARCHIVE
    prior = json.loads((ROOT / "pondflux-levels.json").read_bytes())["issues"]
    meta = json.loads((ROOT / "pondchannels.json").read_bytes())["details"]
    out = {"archive": ARCHIVE, "issues": {}}
    with closing(connect(src)) as db:
        for day in KEYS:
            m = prior[day]["meta"]
            issue = m["issue"]
            cols, times, fields, certified = expanded(u, day, m)
            values = fields["control"]
            j = cols["names"].index(SITE)
            assert cols["channel_ids"][j] == 20
            apply, info = harbortrend.prepare(db, day, cols, times, values, meta)
            peers = donor_indices(meta, cols, SITE)
            recent, _ = get(db, SITE, THERMAL, issue - 86400 + 900, issue)
            pred, complete = forecast(
                values[:, j], [values[:, k] for k in peers.values()], recent, issue
            )
            details = {
                "issue": issue,
                "certified": certified,
                "observed_cycle": complete,
                "drivers": info,
                "thermal_donors": sorted(peers),
                "arrival": clockcheck(db, issue, recent),
            }
            apply(SITE, pred, details)
            checks, observed = matched(db, SITE, issue, times)
            assert observed is not None
            which, y, _ = observed
            details["sample"] = checks
            details["quality"] = screening(times[which], y)
            details["missing_quarters"] = len(times) - len(y)
            details["bands"] = evaluate(times, pred, issue, observed)
            details["decomposition"] = {
                k: components(times[which], issue, v[which] - y)
                for k, v in pred.items()
            }
            out["issues"][day] = details
    (u / "rritemp.json").write_text(json.dumps(out, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    run()
