"""Locate archived cell errors in relation to competing image classifications."""

import sys
from pathlib import Path

import numpy as np
from address import digest, save
from fields import HERE, PARTIAL, inputs, read
from frame import START, representation, tile
from spectral import data


def main(cache):
    for receipt in ("verified", "optics", "spectral"):
        for k, v in read(HERE / (receipt + ".json"))["sha256"].items():
            assert digest(HERE / k) == v
    base = read(HERE / "scores.json")["majority"][START]
    day = PARTIAL[0]
    _, raw, _ = inputs()
    recorded = raw[day][0]
    usable = recorded >= 0
    threshold, _ = representation(True)
    receipt = read(HERE / "optics.json")["receipts"][day]
    proof, flags = data(day, cache, receipt)
    assert proof == read(HERE / "spectral.json")["days"][day]
    all_rows = {}
    for mask in ("matched_physical", "buffer_physical"):
        q = flags[mask]["qa"]
        l = flags[mask]["ledaps"]
        s = flags[mask]["zero"]
        both = usable & (q >= 0) & (l >= 0) & (s >= 0)
        same = both & (recorded == q) & (q == l) & (q == s)
        conflict = both & (recorded == q) & (q != l) & (s == l)
        changed = both & (recorded != q)
        unclear = both & ~same
        support = {
            k: int(v.sum())
            for k, v in (
                ("common", both),
                ("unanimous", same),
                ("ambiguous", unclear),
                ("changed_qa", changed),
                ("both_against_qa", conflict),
            )
        }
        print(mask, support)
        assert support["common"] == support["unanimous"] + support["ambiguous"]
        metrics = {}
        for mode, prior in base["combined"].items():
            p = np.full(len(recorded), -1)
            for fold in base["folds"]:
                hold = tile != fold["phase"]
                if mode == "hold_image":
                    assert np.all(raw[START][0] >= 0)
                    predicted = raw[START][0]
                else:
                    h = fold["methods"][mode]["state"][day]["height_m"]
                    predicted = threshold < h
                p[hold] = predicted[hold]
            assert np.all(p >= 0)
            misses = (p != recorded) & usable
            assert int(misses.sum()) == prior[day]["error"]
            raw_error = int(misses.sum())
            common_error = int((misses & both).sum())
            certain = int((misses & same).sum())
            ambiguous = int((misses & unclear).sum())
            conflicting = int((misses & conflict).sum())
            missing = raw_error - common_error
            assert 0 <= conflicting <= ambiguous and 0 <= missing <= int(
                (usable & ~both).sum()
            )
            assert certain + ambiguous == common_error
            metrics[mode] = {
                "original": raw_error,
                "off_support": missing,
                "original_on_common": common_error,
                "errors_unanimous": certain,
                "errors_unclear": ambiguous,
                "errors_both_against_qa": conflicting,
                "conditional_interval_on_common": [
                    certain,
                    certain + support["ambiguous"],
                ],
            }
            print(mode, raw_error, common_error, certain, ambiguous, conflicting)
        all_rows[mask] = {"support": support, "archived": metrics}
    save(
        HERE / "overlap.json",
        {
            "summary": all_rows,
            "sha256": {
                n: digest(HERE / n)
                for n in ("overlap.py", "overlap.md", "spectral.json")
            },
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    main(Path(sys.argv[2]))
