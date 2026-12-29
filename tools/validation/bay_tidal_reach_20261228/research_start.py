"""Optional Delta research initialization using only pre-issue channel means.

Call initialize once on the unmodified restart in place of west_start.initialize.
Keep primary and backup inputs disjoint in time of use. No junction control,
source concentration or forecast-time observation is changed by this fallback.
"""

import numpy as np
import west_start
from fdmr_plugins.transport import salt_restart


def beyond(measured, difference):
    """Part of an innovation outside an assumed field calibration interval."""
    radius = max(5.0, 0.03 * abs(measured))
    return float(np.sign(difference) * max(0.0, abs(difference) - radius))


def common(values):
    """Only a signed discrepancy supported at every anchor can move inventory."""
    if not values or not np.isfinite(values).all() or min(values) <= 0 <= max(values):
        return 0.0
    return float(min(values, key=abs))


def apply(
    cfg,
    g,
    tr,
    t,
    hist,
    given,
    values,
    info,
    *,
    policy="margin",
    levels=None,
    scales=(1.0, 1.0),
):
    if policy not in ("corridor", "vcu", "margin", "days"):
        raise ValueError("unknown starting policy")
    if (
        len(t) != 301
        or not np.all(np.diff(t) == 300)
        or hist.shape != (301, len(g.channel_ids))
        or values.shape != (301, len(given))
    ):
        raise ValueError("expected aligned 25-hour history")
    if policy == "days" and levels is None:
        raise ValueError("missing 72-hour history")
    logs = info["river"]["gauges"]
    if any("added" in r for r in logs):
        return {"active": False, "reason": "existing pair"}
    old, middle = cfg["salt_start"][:2]
    assert old["site"] == "OH4" and middle["site"] == "VCU"
    reports = []
    for channel, scale in zip((117, 229), scales, strict=True):
        k = g.channel_ids.index(channel)
        idxs = [j for j, s in enumerate(given) if s[1] == k]
        if not idxs:
            return {"active": False, "reason": "missing backup station"}
        (idx,) = idxs
        assert (
            given[idx][0] == "Holland Cut near Bethel Island"
            if channel == 117
            else given[idx][0] == "Victoria Canal near Byron"
        )
        pairs = [
            (int(a), float(b) * scale)
            for a, b in zip(t, values[:, idx], strict=True)
            if np.isfinite(b)
        ]
        item = salt_restart.innovation(t, hist[:, k], pairs)
        if policy == "margin" and "difference" in item:
            item["raw"] = item["difference"]
            item["difference"] = beyond(item["observed"], item["raw"])
        if levels and "difference" in item:
            item["difference"] = levels[channel]["amplitude"]
        reports.append(item)
    a, b = [r.get("difference", 0.0) for r in reports]
    if not common([a, b]):
        return {"active": False, "reason": "support or sign", "reports": reports}

    def weights(ids, anchor, distance):
        return salt_restart._weights(
            g.net,
            [g.channel_ids.index(j) for j in ids],
            g.channel_ids.index(anchor),
            distance,
        )

    if policy == "vcu":
        cells, f = weights(middle["channels"], 229, middle["length_m"])
        delta = b
    else:
        ids = sorted(
            set(old["channels"] + middle["channels"] + [114, 115, 116, 117, 258, 259])
        )
        cells, f = weights(ids, 117, old["length_m"])
        same, h = weights(ids, 229, middle["length_m"])
        np.testing.assert_array_equal(cells, same)
        f = np.maximum(f, h)
        delta = common([a, b])
    base = tr.c[cells]
    inc = np.where(
        tr.v[cells] > 0, np.clip(0.9 * delta * f, -2 * base / 3, 2 * base), 0.0
    )
    before = tr.mass()
    tr.c[cells] += inc
    change = tr.mass() - before
    assert abs(change - inc @ tr.v[cells]) < 1e-10 * before
    tr.added += change
    return {
        "active": True,
        "reports": reports,
        "added": change,
        "n": len(cells),
        "delta": delta,
    }


def initialize(cfg, g, water, tr, issue, times, history, available, readings):
    """The primary pair has priority. Both alternative stations must be present."""
    info = west_start.initialize(
        cfg, g, water, tr, issue, times, history, available, readings
    )
    info["fallback"] = apply(cfg, g, tr, times, history, available, readings, info)
    return info
