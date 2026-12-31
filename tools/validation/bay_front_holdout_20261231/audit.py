"""Offline verification. Never write a second seal."""
import gzip
import json
from pathlib import Path
import sys

import numpy as np

import delay
import forecast
import prior
import review
import stress
from grid import check


def serial(value):
    return json.loads(json.dumps(value, allow_nan=False))


def test_clock():
    sample = np.array([[1.], [3.], [5.]])
    t = review.interpolate(sample, 15*60)
    check(np.array_equal(t, [[1.5], [3.5]]), "quarter hour")
    check(len(review.time_grid(0, 17*60)) == 47, "pier last hour")
    check(review.time_grid(0, 17*60)[0] > 3600, "pier first hour")
    check(np.all(review.time_grid(0, 17*60)-review.time_grid(0, 15*60) == 120),
          "two minute offset")


def audit(base, dest):
    test_clock()
    for metadata, vectors, records, generate in (
            ("forecast", "holdout", {}, forecast.build),
            ("prior", "previous", {"front":forecast.digest(dest/"holdout.jsonl.gz")}, prior.construct),
            ("delay", "synthetic", {}, lambda root, output: delay.delayed(root, dest, output))):
        count = 0
        with gzip.open(dest/(vectors+".jsonl.gz")) as data:
            for row, expected in zip(generate(base, records), data, strict=True):
                check(serial(row) == json.loads(expected), f"{metadata} row {count}")
                count += 1
        header = json.loads((dest/(metadata+".json")).read_bytes())
        check(header.pop("digest") == forecast.digest(dest/(vectors+".jsonl.gz")), "checksum")
        del header["sealed"]
        check(serial(records) == header, "receipt")
        print(metadata, count, "rows and receipt matched")
    for path, scorer in (("results", review.review), ("stress", stress.stress)):
        check(serial(scorer(base, dest)) == json.loads((dest/(path+".json")).read_bytes()), path)
        print(path, "scores matched")


if __name__ == "__main__":
    audit(*map(Path, sys.argv[1:3]))
