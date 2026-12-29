"""Port the successful New York rule as a station estimate, never as a flux."""

import hashlib
import json
import sys
from collections import Counter
from datetime import datetime

import numpy as np

from current_drag import adjust
from drivers import cycle, events, measure, model_flows
from flow_truth import FACTOR, ROOT, SITES
from replay_tide import HERE, frozen, save


def history(ch, t):
    files = [
        "past-" + SITES[ch] + ".json",
        *json.loads((HERE / "public-flow.json").read_text())[str(ch)]["files"],
    ]
    past = {}
    flags = Counter()
    for name in files:
        raw = (ROOT / name).read_bytes()
        z = json.loads(raw)
        assert not any(e["rel"] == "next" for e in z["links"])
        for row in z["features"]:
            p = row["properties"]
            when = datetime.fromisoformat(p["time"]).timestamp()
            assert (
                p["monitoring_location_id"] == "USGS-" + SITES[ch]
                and p["parameter_code"] == "00060"
                and p["unit_of_measure"] == "ft^3/s"
            )
            if t[-1] < when <= t[-1] + 336 * 3600:
                flags[str(p["approval_status"]) + " " + str(p["qualifier"])] += 1
            if (
                not (t[0] <= when <= t[-1])
                or not p["last_modified"]
                or p["value"] is None
            ):
                continue
            if datetime.fromisoformat(p["last_modified"]).timestamp() > t[-1]:
                continue
            x = float(p["value"]) * FACTOR
            assert when not in past or past[when] == x
            past[when] = x
    return (
        np.array([past.get(k, np.nan) for k in t]),
        dict(flags),
        hashlib.sha256((ROOT / files[0]).read_bytes()).hexdigest(),
    )


def matching(t, y, q):
    a = events(t, y)
    b = events(t, np.where(np.isfinite(y), q, np.nan))
    gaps = sorted(
        (abs(u - v), i, j)
        for i, (u, x) in enumerate(a)
        for j, (v, z) in enumerate(b)
        if x == z and abs(u - v) <= 10800
    )
    pairs = {}
    for d, i, j in gaps:
        if i not in pairs and j not in pairs.values():
            pairs[i] = j
    return pairs, np.array([v for v, z in b])


def assess(t, y, q, x, hold):
    before = cycle(t, y, q)
    after = cycle(t, y, x)
    assert np.array_equal(np.sign(q), np.sign(x)) and abs(q.mean() - x.mean()) < 1.0e-7
    a, b = matching(t, y, q)
    c, d = matching(t, y, x)
    moved = float(np.max(abs(b - d)) / 60)
    ratios = {m: after["error"][m] / before["error"][m] for m in ("rmse", "mae")}
    mask = np.isfinite(y)
    return {
        "before": before,
        "after": after,
        "ratios": ratios,
        "won": max(ratios.values()) < 1,
        "matched": a == c,
        "move": moved,
        "safe": a == c
        and moved <= 5
        and after["absolute_minutes"] <= before["absolute_minutes"] + 1
        and max(ratios.values()) <= 1.05,
        "hold": measure(hold - y[mask]) if hold is not None else None,
    }


def make(case):
    (w, _src, g, i, _last, _tr, clock, *_), _ = frozen(case)
    dates, forecast, _ = model_flows(case)
    positions = json.loads((HERE / "public-flow.json").read_text())
    ts = clock[i - 573 : i + 1 : 3]
    assert ts[-1] == clock[i] and len(ts) == 192
    out = {}
    arrays = {"t": ts}
    with np.load(HERE / (case + "-usgs.npz")) as obs:
        np.testing.assert_array_equal(obs["t"], dates)
        for ch, y in zip(obs["keys"].tolist(), obs["flow"].T, strict=True):
            f = positions[str(ch)]["fraction"]
            axis = clock[i - 576 : i + 1] - 150
            flows = w.flow[i - 576 : i + 1, g.channel_ids.index(ch)] @ np.array(
                [1 - f, f]
            )
            model = np.interp(ts, axis, flows)
            observed, flags, sha = history(ch, ts)
            row = out[ch] = {"flags": flags, "sha": sha}
            arrays[str(ch) + "obs"] = observed
            arrays[str(ch) + "model"] = model
            recent = observed[-24:]
            hold = (
                float(recent[np.isfinite(recent)][-1])
                if np.isfinite(recent).any()
                else None
            )
            for name, n in (("five", 480), ("full", len(y))):
                q = forecast[ch][:n]
                x, info = adjust(observed, model, q)
                row[name] = dict(estimate=info, **assess(dates[:n], y[:n], q, x, hold))
                arrays[str(ch) + name] = x
    save(case + "-drag.json", out)
    np.savez_compressed(HERE / (case + "-drag.npz"), **arrays)
    print(case, [v["full"]["won"] for v in out.values()])


if __name__ == "__main__":
    make(sys.argv[1])
