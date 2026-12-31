"""Offline controls. No fetch and no verification data required."""
from datetime import datetime
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

from currents import calculate
from seal import build, check, ISSUE, TEST
from verify import days_elapsed, restore, score, same_deployment


def rejects(call):
    try:
        call()
    except ValueError:
        return
    raise AssertionError("guard failed open")


def main(root, folder, cycle, ledger):
    for name in ("pressure-0600", "currents-0600"):
        receipt, saved = restore(folder, name)
        if name == "pressure-0600":
            info, arrays = build(root/"store/fdmr.sqlite")
        else:
            info, arrays = calculate(root, folder, cycle, ledger)
        check(set(arrays) == set(saved), "fields changed")
        for key in arrays:
            check(np.array_equal(saved[key], arrays[key]), "forecast changed")
        print(name, receipt["sealed"], len(saved), "exact forecast replay")
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory/(name+".npz")).write_bytes(b"altered")
            rejects(lambda: restore(directory, name))
    rejects(lambda: days_elapsed(ISSUE))
    rejects(lambda: days_elapsed(ISSUE+86400+179))
    targets = TEST[7::8]
    y = np.ones(len(targets), complex)
    a = np.column_stack([y, y+3.-4.j])
    early = targets <= int(datetime.fromisoformat(info["model"]["native_through"]).timestamp())
    labels = ("exact", "offset")
    complete = score(a, y, labels, 14, early=early)
    assert complete["horizon"]["rmse"] == dict(exact=0., offset=5.)
    assert complete["source_period"]["n"] + complete["extension_period"]["n"] == 168
    assert "extension_period" not in score(a, y, labels, 3, early=early)
    assert "horizon" not in score(a, y, labels, 13)
    y[:3] = np.nan
    assert "rmse" in score(a, y, labels, 14)["days"][0]
    y[3] = np.nan
    assert "rmse" not in score(a, y, labels, 14)["horizon"]
    assert "rmse" not in score(a, y, labels, 14)["days"][0]
    meta = info["meters"]["s06010"]
    assert same_deployment(meta, meta)
    assert not same_deployment(meta, dict(meta, deployment={}))
    assert not same_deployment(meta, dict(meta, bins=[]))
    print("Digest, elapsed time, missing clocks, vector units, same deployment and common support passed")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:5]))
