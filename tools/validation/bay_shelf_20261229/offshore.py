"""Repeat pressure tests along geographically independent atmospheric paths."""

import json
from pathlib import Path

import numpy as np
from support_strait import LEVELS, dump

from archive_shelf import DAYS, LEADS, ST
from shelf_fronts import DECAY, departures, distances
from shelf_scores import evaluate_panel, targets
from shelf_support import decode


def paths():
    doc = json.loads(Path("footprint.json").read_bytes())
    result = {}
    for name, v in doc["profiles"].items():
        if name == "original" or v["clearance"]:
            result[name] = np.array([row["position"] for row in v["points"]])
    return result


def fields(data):
    proposals = paths()
    grid = np.vstack(list(proposals.values()))
    out = np.full((len(DAYS), 337, len(grid)), np.nan)
    for i, d in enumerate(DAYS):
        if not np.isfinite(data["press"][i]).all():
            continue
        series = []
        for h in LEADS:
            values, clock = decode(d, h, grid)
            assert clock <= data["origin"][i]
            series.append(values)
        for j, v in enumerate(np.array(series).T):
            out[i, :, j] = np.interp(9 + np.arange(337), LEADS, v)
    np.testing.assert_allclose(
        out[:, :, :9], np.load(ST / "pressure-shelf.npz")["pressure"], rtol=0, atol=0
    )
    return {k: out[:, :, 9 * j : 9 * j + 9] for j, k in enumerate(proposals)}


def apply(data, scenes, delay):
    versions = paths()
    base = np.load(ST / f"forecast-{delay}.npz")
    results = {"control": base["weighted"], "plain": base["control"]}
    for name, grid in versions.items():
        assert grid.shape == (9, 2) and grid[6, 1] == 38.0
        position = distances(grid)
        for method, speed in (("local", 0), ("wave", 3)):
            q = np.full_like(results["control"], np.nan)
            for i in range(len(DAYS)):
                earlier = (
                    data["prior"][i, -72:, 0]
                    if delay == 1
                    else data["prior"][i, :72, 0]
                )
                obs = earlier[np.isfinite(earlier)]
                p = scenes[name][i]
                if len(obs) < 58 or not np.isfinite(p).all():
                    continue
                response = departures(position, p, obs[-1], obs.mean(), speed)[:, 6]
                q[i, :, :7] = results["plain"][i, :, :7] + (DECAY * response)[:, None]
            results[f"{name}_{method}"] = q
    np.testing.assert_allclose(
        results["original_local"][:, :, :7],
        results["control"][:, :, :7],
        atol=1e-10,
        rtol=0,
    )
    return results


def main():
    data = dict(np.load(ST / "inputs.npz"))
    observations = targets(data)
    scenarios = fields(data)
    np.savez_compressed(ST / "offshore-pressure.npz", **scenarios)
    reports = {}
    for delay in (1, 5):
        pred = apply(data, scenarios, delay)
        np.savez_compressed(ST / f"offshore-{delay}.npz", **pred)
        reports[str(delay)] = evaluate_panel(observations, pred, LEVELS, daily=False)
        if delay == 1:
            reports["finite"] = evaluate_panel(
                targets(data, "raw"), pred, LEVELS, daily=False
            )
    dump("offshore", reports)


if __name__ == "__main__":
    main()
