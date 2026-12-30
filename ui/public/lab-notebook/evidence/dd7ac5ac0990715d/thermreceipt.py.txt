"""Target reporting latency and instrument offset sensitivity with fixed peers."""

import json
import os
from contextlib import closing
from pathlib import Path

from thermdecay import prepare
from thermfront import (
    ARCHIVE,
    BANDS,
    KEYS,
    ROOT,
    THERMAL,
    connect,
    digest,
    donor_indices,
    expanded,
    forecast,
    get,
    matched,
    scores,
)


def receipts(db, site, issue, accepted):
    rows = db.execute(
        """
      SELECT o.t,o.fetched_at FROM obs o JOIN series s ON o.series_id=s.id
      WHERE s.source='cdec' AND s.site=? AND s.parameter=?
      AND o.t>? AND o.t<=?""",
        (site, THERMAL, issue - 86400, issue),
    )
    clocks = {t: f for t, f in rows if t in accepted}
    assert accepted.keys() == clocks.keys()
    timely = [t for t, f in clocks.items() if f is not None and f <= issue]
    return {
        "n": len(clocks),
        "missing": sum(int(f is None) for f in clocks.values()),
        "retrieved": len(timely),
        "retrieved_age_s": issue - max(timely) if timely else None,
    }


def altered(pred, f, y, sample, offset):
    # The local-fast term and all peer slow departures are invariant to y0.
    delta = sample + offset - pred["hold"][0]
    return y + offset, {
        "point": pred["damped"] + f * delta,
        "hold": pred["hold"] + delta,
        "channel": pred["channel"],
        "fresh": pred["damped"] + f * offset,
    }


def study(db, s, obs, pred, f, issue, times):
    ix, y, _ = obs
    lead = (times[ix] - issue) / 3600
    data = {}
    for mode, delay, offset in (
        ("original", 0, 0.0),
        ("late1", 3600, 0.0),
        ("late4", 14400, 0.0),
        ("lower", 0, -0.1),
        ("higher", 0, 0.1),
    ):
        newest = issue - delay
        history, _ = get(db, s, THERMAL, newest - 14400, newest)
        if not history:
            data[mode] = None
            continue
        t = max(history)
        assert newest - 14400 <= t <= newest
        corrected, fields = altered(pred, f, y, history[t], offset)
        entry = {"lag_s": int(issue - t), "bands": {}}
        for k, (lo, hi) in BANDS.items():
            keep = (lead > lo) & (lead <= hi)
            entry["bands"][k] = scores(
                corrected[keep], {name: z[ix[keep]] for name, z in fields.items()}
            )
        data[mode] = entry
    return data


def run():
    src = Path(os.environ["REF"])
    assert digest(src) == ARCHIVE
    u = Path(os.environ["U"])
    m0 = json.loads((ROOT / "pondflux-levels.json").read_bytes())["issues"]
    meta = json.loads((ROOT / "pondchannels.json").read_bytes())["details"]
    result = {"archive": ARCHIVE, "issues": {}}
    with closing(connect(src)) as db:
        for day in KEYS:
            m = m0[day]["meta"]
            issue = m["issue"]
            cols, times, fields, certified = expanded(u, day, m)
            values = fields["control"]
            rows = {}
            factors = {}
            apply, log = prepare(db, day, cols, times, values, meta, factors)
            result["issues"][day] = {
                "issue": issue,
                "stations": rows,
                "certified": certified,
                "digest": log["digest"],
            }
            for j, s in enumerate(cols["names"]):
                if not (meta[s]["eligible"] or meta[s]["original"]):
                    continue
                recent, _ = get(db, s, THERMAL, issue - 86400 + 900, issue)
                peers = donor_indices(meta, cols, s)
                projected = forecast(
                    values[:, j], [values[:, k] for k in peers.values()], recent, issue
                )
                _, obs = matched(db, s, issue, times)
                if obs is None:
                    continue
                rows[s] = {
                    "receipt": receipts(db, s, issue, recent),
                    "original": meta[s]["original"],
                }
                if not meta[s]["original"]:
                    pred, _ = projected
                    apply(s, pred, {})
                    rows[s]["cases"] = study(db, s, obs, pred, factors[s], issue, times)
    (u / "thermreceipt.json").write_text(
        json.dumps(result, separators=(",", ":"), allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    run()
