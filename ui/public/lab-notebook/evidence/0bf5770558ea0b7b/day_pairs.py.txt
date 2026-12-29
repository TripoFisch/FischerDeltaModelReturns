"""Reuse the published prediction and scoring functions with a new source only."""

from pathlib import Path
from unittest.mock import patch

import numpy as np

import seasonal_score as score
import seasonal_totals as report
from seasonal_inputs import HERE, lock, put, read, sha
from seasonal_models import ATMOS


def lookup(name):
    if name == "forcing":
        return read("wednesday")
    return read(name)


def revised(name):
    if name == "spring":
        return read("repeated")
    return read(name)


def bind(source, target):
    def resolve(name):
        return lock(target) if name == source else lock(name)

    return resolve


def save(source, target):
    def publish(path, row):
        assert path == Path(source)
        put(Path(target), row)

    return publish


def verify():
    before = read("spring")
    after = read("repeated")
    assert before["frozen"] == after["frozen"]
    count = 0
    for date, issue in before["issues"].items():
        alternate = after["issues"][date]
        for kind, row in issue["scenarios"].items():
            for site, entry in row["sites"].items():
                check = alternate["scenarios"][kind]["sites"][site]
                assert entry["support"] == check["support"]
                for key, result in entry["methods"].items():
                    assert key not in ATMOS
                    assert check["methods"][key] == result
                    count += 1
        paths = []
        for base, record in ((HERE, issue), (HERE / "repair", alternate)):
            path = base / "lab" / record["private"]["file"]
            assert sha(path.read_bytes()) == record["private"]["sha256"]
            paths.append(path)
        with (
            np.load(paths[0], allow_pickle=False) as original,
            np.load(paths[1], allow_pickle=False) as rerun,
        ):
            for name in original.files:
                assert np.array_equal(original[name], rerun[name], equal_nan=True)
    print("Matched nonweather predictions", count)


def main():
    root = HERE / "repair"
    (root / "lab").mkdir(parents=True, exist_ok=False)
    with patch.multiple(
        score,
        HERE=root,
        read=lookup,
        lock=bind("spring.sha256", "repeated.sha256"),
        put=save("spring.json", "repeated.json"),
    ):
        score.run(2017)
    verify()
    with patch.multiple(
        report,
        read=revised,
        lock=bind("report.sha256", "review.sha256"),
        put=save("report.json", "review.json"),
    ):
        report.main()
    assert read("review")["totals"]["autumn"] == read("report")["totals"]["autumn"]


if __name__ == "__main__":
    main()
