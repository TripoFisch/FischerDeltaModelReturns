"""Verify the sealed, single-location radar diagnostic on identical UTC hours."""
import argparse
import json
from pathlib import Path

import numpy as np

from closure import require
from radar_proxy import CENTER, DATASET, GRID, target
from sources import digest

ARMS = ("carrier", "original", "face", "slope", "both")
SUPPORT = ("area", "point")
SERVER = "https://dods.ndbc.noaa.gov/thredds/ncss/grid"


def sealed(directory):
    receipt = directory / "shear-receipt.json"
    expected = Path(__file__).with_name(receipt.name)
    require(digest(receipt) == digest(expected), "unrecognized lock")
    lock = json.loads(receipt.read_bytes())
    path = directory / "surface.json"
    require(digest(path) == lock["files"][path.name], "changed forecast")
    for name, sha in lock["code"].items():
        require(digest(Path(__file__).with_name(name)) == sha, "changed computation")
    surface = json.loads(path.read_bytes())
    require(surface["position"] == CENTER.tolist() and surface["dataset"] == DATASET and
            surface["provider"] == "ndbc_ncss", "wrong observation operator")
    return lock, surface


def readings(folder):
    """Only the retained NDBC provider, at recorded sample times, can score."""
    path = folder / GRID
    status = path.with_suffix(".status.json")
    pre = (digest(path), digest(status))
    stamp = json.loads(status.read_bytes())
    last = stamp["last_success"]
    require(stamp["status"] == "success" and last["source"] == dict(
        dataset=DATASET, provider="ndbc_ncss", server=SERVER), "unverified source")
    require(not last.get("provider_history_merged", False), "merged source")
    y, x = target(path)
    with np.load(path, allow_pickle=False) as dataset:
        require(str(dataset["server"]) == SERVER, "wrong radar service")
        dates = dataset["t"]
        require(len(dates) and np.isfinite(dates).all() and (dates == np.floor(dates)).all()
                and (np.diff(dates) > 0).all() and (dates % 3600 == 0).all(), "invalid timestamps")
        require([float(dates[0]), float(dates[-1])] == last["window"], "unexpected cache bounds")
        require(last["completed_at"] >= dates[-1], "invalid acquisition time")
        obs = {}
        values = {k: dataset[k][:, y, x] for k in dataset.files if k in ("u", "v") or k.startswith("qc_")}
        for i, t in enumerate(dates):
            obs[int(t)] = {k: float(v[i]) if np.isfinite(v[i]) else None for k, v in values.items()}
    require((digest(path), digest(status)) == pre, "radar changed during verification")
    meta = dict(radar=pre[0], status=pre[1], file=path.name, window=last["window"],
                acquired=last["completed_at"], quality_policy=last["quality_policy"])
    return obs, meta


def compare(lock, surface, obs):
    """Never score a different hour set for two variants."""
    rows = []
    for hour in surface["hours"]:
        t = hour["time"]
        item = dict(time=t)
        rows.append(item)
        if t < lock["saved_at"] + 3600:
            item["omitted"] = "less than one hour after receipt"
        elif not hour["available"]:
            item["omitted"] = hour["reason"]
        elif t not in obs:
            item["omitted"] = "no observation at target time"
        elif obs[t]["u"] is None or obs[t]["v"] is None:
            item["omitted"] = "incomplete radar vector"
        else:
            item["observed"] = obs[t]
            measured = np.array([obs[t]["u"], obs[t]["v"]])
            item["error_m_s"] = {mode: {k: float(np.linalg.norm(
                np.asarray(hour["forecast"][k][mode]) - measured)) for k in ARMS}
                for mode in SUPPORT}
    valid = [r["error_m_s"] for r in rows if "error_m_s" in r]
    scores = {mode: {k: float(np.sqrt(np.mean([r[mode][k]**2 for r in valid])))
                    for k in ARMS} for mode in SUPPORT} if valid else None
    return dict(hours=len(rows), paired=len(valid), saved=lock["saved_at"], position=surface["position"],
                scope="single-site surface proxy only", rejected_arms=["original", "face"],
                primary="area", vector_rmse_m_s=scores, records=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("frozen", "observations", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    lock, surface = sealed(args.frozen)
    obs, meta = readings(args.observations)
    results = compare(lock, surface, obs)
    results["source"] = meta
    results["receipt"] = digest(args.frozen / "shear-receipt.json")
    with args.out.open("x", encoding="utf8") as handle:
        json.dump(results, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")
    print("Paired hours", results["paired"], "of", len(surface["hours"]), results["vector_rmse_m_s"])


if __name__ == "__main__":
    main()
