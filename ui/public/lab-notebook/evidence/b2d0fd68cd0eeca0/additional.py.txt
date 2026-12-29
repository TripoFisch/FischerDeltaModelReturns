"""Start two additional historical windows without exposing later readings."""

import pickle
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
from warm import check, driver, dump, means, qd, sha, solve

HERE = Path(__file__).resolve().parent
WINDOWS = {"aug19": "2026-08-19T08:00:00Z", "oct18": "2026-10-18T08:00:00Z"}
PKG = "ba6a3d45769870e54bde48b8a6b4accc971be631803d1089169caeee9924f874"


def prepare(base, case):
    assert check(base) == PKG
    start = driver.utc_stamp(WINDOWS[case])
    end = start + 336 * 3600
    meta = {"case": case, "package": PKG, "origin": start, "end": end}
    path = Path(case + ".cache")
    raw = Path(case + "-truth.npz")
    assert not path.exists()

    def paired(
        water,
        src,
        grid,
        first,
        last,
        initial,
        origin,
        settings,
        given,
        held,
        analysis,
        verify,
    ):
        assert (
            grid.dt == 300
            and len(grid.channel_ids) == 553
            and len(held) == 8
            and origin == start
        )
        clock = grid.t0 + grid.dt * np.arange(last + 1)
        issue = qd.record_of(grid, origin)
        assert clock[issue] == start and clock[-1] == end and issue - first == 7 * 288
        begin = issue - 300
        prior = np.full((301, len(grid.channel_ids)), np.nan)

        def observe(i, tr, *_):
            if i >= begin:
                prior[i - begin] = means(tr)

        meta["initial"] = driver.state_digest(initial)
        _, _, tr, _ = qd.run(
            water,
            src,
            grid,
            first,
            issue,
            [],
            every=last + 1,
            start=solve.snapshot(initial),
            tally=observe,
        )
        assert np.isfinite(prior).all()
        meta.update(
            state=driver.state_digest(tr),
            issue=int(issue),
            names=[x[0] for x in given + held],
        )
        np.savez_compressed(raw, time=clock, values=verify)
        with path.open("xb") as fp:
            pickle.dump(
                (
                    water,
                    src,
                    grid,
                    issue,
                    last,
                    tr,
                    clock,
                    given,
                    held,
                    prior,
                    analysis[begin : issue + 1].copy(),
                ),
                fp,
                protocol=5,
            )
        return {}

    with patch.object(driver, "paired", paired):
        run = driver.run(
            base / "region",
            base / "run",
            base / "gauges.sqlite",
            "own",
            21,
            origin=start,
            end=end,
            warmup_days=7,
            conditional_observed_boundaries=True,
            dsstool=base / "runtime/dsstool",
        )
    assert check(base) == PKG and run["forecast_hours"] == 336
    meta.update(water=run["own_water_sha256"], cache=sha(path), truth=sha(raw))
    for k in [
        "effective_inputs_sha256",
        "observation_store_sha256",
        "region_sha256",
        "held_out",
    ]:
        meta[k] = run[k]
    dump(Path(case + "-warm.json"), meta)
    dump(HERE / (case + "-inputs.json"), meta)
    print(case, meta["truth"], meta["state"])


if __name__ == "__main__":
    prepare(Path(sys.argv[1]), sys.argv[2])
