"""Test offshore propagation with the same coastal terrain and interior gauges."""

import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import inlet
import numpy as np
from gradient import pack, pressure
from support import save

HERE = Path(__file__).resolve().parent


def run(event, mode, scale=8):
    flags = mode.split("-")
    if "field" in flags or "pressure" in flags:
        assert event == "sandy"

    domain = inlet.domain

    def grid(scale, mode):
        return domain(scale, "banks", -73.905 if "wide" in flags else -73.965)

    def instrument(cfg):
        # Nearest active water cell within 1.5 km. Exclude peak wave
        # heights and sites outside this domain. No observation enters the solver.
        from stations import load

        row, col = np.divmod(np.arange(len(cfg["active"])), cfg["nx"])
        _, info = grid(scale, "banks")
        j, i = divmod(cfg["probes"][4], cfg["nx"])
        x = info[4][0] + (col - i) * cfg["dx"] / 111195 / np.cos(np.radians(40.54))
        y = info[4][1] + (row - j) * cfg["dy"] / 111195
        wet = np.array(cfg["active"]) & (np.array(cfg["depth"]) >= 0.15)
        wet[cfg["open"] + cfg["north"]] = False
        records = {}
        for key, (lon, lat, kind, height, when) in load().items():
            if kind != "storm tide" or not (
                x.min() < lon < x.max() and y.min() < lat < y.max()
            ):
                continue
            distance = 111195 * np.hypot((x - lon) * np.cos(np.radians(40.54)), y - lat)
            k = int(np.argmin(np.where(wet, distance, np.inf)))
            if distance[k] <= 1500:
                records[key] = {
                    "cell": k,
                    "distance_m": float(distance[k]),
                    "obs_m": height,
                    "obs_utc": when,
                }
        return records

    def solve(cfg):
        if "calm" in flags or "north" in flags:
            cfg["tx"] = [0] * len(cfg["sea"])
        if "calm" in flags or "east" in flags:
            cfg["ty"] = [0] * len(cfg["sea"])
        if "half" in flags:
            cfg["dt"] /= 2
        data = {
            **cfg,
            "edge": flags[0],
            **pack(cfg, scale, "field" if "field" in flags else "faces"),
            "vector": "plain" not in flags,
            "rotation": "turn" in flags,
            "pressure": pressure(cfg) if "pressure" in flags else None,
            "velocity": "velocity" in flags or "advect" in flags,
            "transport": "advect" in flags,
            "resistance": "bed" in flags,
        }
        extra = instrument(cfg) if "audit" in flags else {}
        data["probes"] = cfg["probes"] + [r["cell"] for r in extra.values()]
        p = subprocess.run(
            ["node", str(HERE / "radiation.mjs"), "--ocean"],
            input=json.dumps(data, allow_nan=False),
            text=True,
            capture_output=True,
            check=False,
        )
        if p.returncode:
            raise RuntimeError(p.stderr[-800:])
        result = json.loads(p.stdout)
        z = np.array(result.pop("result"))
        assert (
            result["peakCourant"] < 1
            and result["lost"] == 0
            and result["closure"] < 1e-9
        )
        if extra:
            from support import utc

            for i, r in enumerate(extra.values(), start=len(cfg["probes"])):
                curve = z[240:, i]
                j = int(np.argmax(curve))
                r.update(
                    model_m=float(curve[j]),
                    model_utc=utc(inlet.stamp("2012-10-29 06:00") + 360 * j),
                )
            result["independent"] = extra
        return z[:, : len(cfg["probes"])], result

    def write(_, row):
        row["mode"] = mode
        series = row["checks"].pop("storageSeries")
        row["storage_m3"] = series[240:]
        if "uncorrected" in row["checks"]:
            row["checks"]["uncorrected"].pop("storageSeries")
        print(
            mode, round(row["checks"]["peakFlood"] / 1e6, 3), "million m3", flush=True
        )
        save(f"ocean_{mode}_{event}_{scale}", row)

    with (
        patch.object(inlet, "domain", grid),
        patch.object(inlet, "solve", solve),
        patch.object(inlet, "save", write),
    ):
        inlet.trial(event, "hook" if "inverse" in flags else "banks", scale)


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], int(sys.argv[3]))
