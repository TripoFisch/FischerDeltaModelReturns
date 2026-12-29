"""Verify primary score tables without observation files, model or network."""

import hashlib
import json
from pathlib import Path

import numpy as np


def verify(path, digest):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, path


def close(a, b):
    np.testing.assert_allclose(a, b, atol=1e-11, rtol=1e-10)


def scores():
    index = json.loads(Path("issue-sums.json").read_bytes())
    path = Path(index["file"])
    verify(path, index["sha256"])
    raw = dict(np.load(path, allow_pickle=False))
    levels = currents = empty = 0
    for label, sha in index["reports"].items():
        path = Path(label + ".json")
        verify(path, sha)
        report = json.loads(path.read_bytes())
        level = label.startswith("levels-")
        values = {
            k[len(label) + 1 :]: v
            for k, v in raw.items()
            if k.startswith(label + "_") and not k.startswith(label + "_b2_")
        }
        starts = values["dates"]
        keys = values["models"]
        assert len(np.unique(starts)) == len(starts) and np.all(np.diff(starts) > 0)
        if level:
            assert list(values["sites"]) == report["sites"]
        for band, (first, last) in index["bands"].items():

            def total(field, values=values, band=band):
                return values[band + "_" + field].sum(axis=0)

            rows = values[band + "_n"]
            n = total("n")
            assert np.all((rows >= 0) & (rows <= last - first + 1))
            assert len(rows) == len(starts)
            if level:
                data = report["principal"]["bands"][band]
                counts = (rows > 0).sum(0)
                close(n, data["hours"])
                close(counts, data["complete"])
                assert (counts >= 4).all()
                record = data["metrics"]
            else:
                record = report["history"][band]
                assert record["pairs"] == n and record["starts"] == (rows > 0).sum()
                if record["starts"] < 4:
                    assert "models" not in record
                    empty += 1
                    continue
                assert record["active"] == total("active")
            for i, key in enumerate(keys):
                row = record["models"][key]
                rmse = np.sqrt(total("squared")[..., i] / n)
                close(rmse, row["rmse"])
                close(total("absolute")[..., i] / n, row["mae"])
                if level:
                    close(total("sum")[..., i] / n, row["bias"])
                    close(rmse.mean(), row["equal_rmse"])
                    levels += len(rmse)
                else:
                    close(total("sum")[i] / n, row["flood_bias"])
                    assert total("wrong")[i] == row["wrong"]
                    currents += 1
    print("Level RMSE, absolute and signed scores:", levels)
    print("Vector RMSE, absolute, along-axis bias and reversal scores:", currents)
    print("Unsupported meter year-bin horizons:", empty)


def hydraulics():
    cases = []
    for year in (2020, 2022):
        kernels = json.loads(Path(f"budget-{year}.json").read_bytes())
        for row in kernels["variants"].values():
            assert max(row["residuals"].values()) <= 1e-7
            f = Path(row["file"])
            verify(f, row["sha256"])
            with np.load(f, allow_pickle=False) as series:
                assert np.all(np.isfinite(series["velocity"]))
                close(series["level"][:, 0], 1.0)
            cases.append(row)
    assert len(cases) == 26
    sections = json.loads(Path("district.json").read_bytes())
    for case in sections.values():
        for row in case["sections"].values():
            assert row["max_harmonic_gap"] < 1e-7
    cb = json.loads(Path("chesapeake-tide.json").read_bytes())
    for name, run in cb["predictions"].items():
        if "withheld" in run:
            assert name == "inshore"
            continue
        assert max(run["unit_boundary"]["errors"].values()) <= 1e-7
        close(run["ratio"] * cb["case"]["sea_range_ft"], run["estimated_range_ft"])
        close(
            run["difference_cm"],
            30.48 * (run["estimated_range_ft"] - cb["case"]["lab_range_ft"]),
        )
    print("Verified 26 transfer files, 4 profiles and the Chesapeake response checks.")


if __name__ == "__main__":
    scores()
    hydraulics()
