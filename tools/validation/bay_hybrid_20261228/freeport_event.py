"""A check of the raw event and competing public readings. No target correction."""

from pathlib import Path
import json
import hashlib
from datetime import datetime
import os
import numpy as np
from thermal_memory import HERE, put, ISSUES, H, inputs


def check():
    build = Path(os.environ["RESEARCH"])
    with np.load(build / "build/heat.npz") as z:
        j = z["names"].tolist().index("FPT")
        delta = z["pred"][:, j, :, :, 4] - z["truth"][:, j, :, :]
    counts = np.isfinite(delta).sum(2)
    day = np.nansum(delta, 2) / np.maximum(counts, 1)
    shift = np.load(HERE / "anchor-adjustments.npz")["moves"][:, j, 1]
    gains = ((day**2 - (day + shift[:, None]) ** 2) * (counts > 0)).sum(1)
    peak = int(np.nanargmax(abs(gains)))
    assert peak == 14
    _, data = inputs()
    t = int(ISSUES[peak])
    lookup = {s: dict(v[:, :2]) for s, v in data.items()}
    series = lookup["FPT"]
    hours = np.arange(t - 11 * H, t + 6 * H, H)
    out = dict(
        issue=t,
        largest_gain=gains[peak],
        without_gain=np.nansum(gains) - gains[peak],
        before=max((h, x) for h, x in series.items() if h < min(hours)),
        after=min((h, x) for h, x in series.items() if h > max(hours)),
    )
    assert len({series[u] for u in hours}) == 1
    out["synchronized"] = {}
    for s in ("FPT", "LIS", "VER", "RVB"):
        a = [lookup[s][u] for u in hours if u in lookup[s]]
        out["synchronized"][s] = [len(a), min(a), float(np.mean(a)), max(a)]
    flagged = []
    for i, issue in enumerate(ISSUES):
        a = data["FPT"]
        a = a[(a[:, 0] > issue - 168 * H) & (a[:, 0] <= issue)]
        gap = float(np.diff(a[:, 0]).max() / H)
        changes = np.abs(np.diff(a[:, 1]))
        repeated = np.array(
            [
                (h == H and z == 0)
                for h, z in zip(np.diff(a[:, 0]), changes, strict=True)
            ]
        )
        longest = int(np.diff(np.flatnonzero(np.r_[True, ~repeated, True])).max())
        jump = np.where(np.diff(a[:, 0]) == H, changes, 0.0)
        rebound = (jump[1:] > 2) & (jump[:-1] > 2) & (abs(a[2:, 1] - a[:-2, 1]) <= 0.3)
        flagged.append(
            dict(
                issue=issue,
                available=len(a),
                maximum_gap=gap,
                repeat=longest,
                step=jump.max(),
                isolated=int(rebound.sum()),
                gain=float(gains[i]) if np.isfinite(gains[i]) else None,
            )
        )
    put("freeport-issues.json", flagged)
    path = build / "input/freeport-continuous.json"
    body = path.read_bytes()
    records = [row["properties"] for row in json.loads(body)["features"]]
    assert len(records) == 950
    out["source"] = hashlib.sha256(body).hexdigest()
    out["instruments"] = {}
    for sid in sorted({x["time_series_id"] for x in records}):
        block = [x for x in records if x["time_series_id"] == sid]
        readings = {
            int(datetime.fromisoformat(x["time"]).timestamp()): float(x["value"])
            for x in block
        }
        assert len(readings) == len(block)
        sample = out["instruments"][sid] = dict(
            approval=sorted({x["approval_status"] for x in block}),
            n=len(block),
            flags=sorted({str(x["qualifier"]) for x in block}),
            min=min(readings.values()),
            max=max(readings.values()),
        )
        for key, flag in [("during", True), ("other", False)]:
            times = sorted(u for u in readings if u in series and (u in hours) == flag)
            diff = np.array([readings[u] - series[u] for u in times])
            if times:
                sample[key] = dict(
                    n=len(times),
                    mean_difference=diff.mean(),
                    mae=abs(diff).mean(),
                    min=min(readings[u] for u in times),
                    max=max(readings[u] for u in times),
                )
            else:
                sample[key] = {"n": 0}
    meta = json.loads((build / "input/freeport-channels.json").read_text())["features"]
    for sid, d in out["instruments"].items():
        props = next(x["properties"] for x in meta if x["id"] == sid)
        d.update(location=props["web_description"])
    (HERE / "freeport-continuous.json").write_bytes(body)
    put("freeport-series.json", [x for x in meta if x["id"] in out["instruments"]])
    put("freeport-check.json", out)
    print(out)


if __name__ == "__main__":
    check()
