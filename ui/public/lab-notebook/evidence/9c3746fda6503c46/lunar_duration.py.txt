"""Compare the duration of a timing adjustment using no future observations."""

import sys
from pathlib import Path

import numpy as np
from freeze_shape import BASE, freeze
from lunar_transfer import midpoint, shared
from pulse_clock import CORE, CYCLE, earlier, infer
from pulse_veto import consistent, older, votes

METHODS = ("direct", "half", "short", "gentle", "prior", "overlap")


def predict(y, mean, lag, guard):
    np.testing.assert_array_equal(mean, 0.5 * (lag + guard))
    new = earlier(y)
    old = older(y)
    t = np.arange(1, len(mean) + 1)
    proposed = midpoint(new, mean)
    direct = np.exp(-t / 480.0) * proposed
    quick = np.exp(-t / CYCLE) * proposed
    factor = votes(old, mean[CORE], direct[CORE])[1]
    both = np.zeros_like(mean)
    if consistent(infer(new, mean), infer(old, mean)):
        both = shared(direct, np.exp(-t / 480.0) * midpoint(old, mean))
    out = (direct, 0.5 * direct, quick, 0.5 * quick, factor * direct, both)
    return {k: np.maximum(0.0, mean + v) for k, v in zip(METHODS, out, strict=True)}


def verify(dest):
    import json

    from freeze_shape import DATES, read

    here = Path(__file__).resolve().parent
    prev = json.loads(
        (here.parent / "salt_lunar_transfer_20261230/receipts.json").read_bytes()
    )
    locks = json.loads((here / "receipts.json").read_bytes())
    for case in DATES:
        for cut in ("actual", "week"):
            k = case + "-" + cut
            prior = read(dest.parent / "lunar" / (k + ".npz"), prev[k]["locked"])
            new = read(dest / (k + ".npz"), locks[k]["locked"])
            for field in ("hold", "t", "mean", "direct", "half"):
                np.testing.assert_array_equal(prior[field], new[field])


if __name__ == "__main__":
    d = Path(sys.argv[2])
    if sys.argv[1] == "freeze":
        freeze(d, METHODS, predict)
    elif sys.argv[1] == "assess":
        verify(d)
        from score_shape import score

        score(d, d, BASE + METHODS, Path(__file__).with_name("receipts.json"))
    elif sys.argv[1] == "compare":
        from compare_station import compare

        compare(d, METHODS)
    else:
        raise ValueError("expected freeze, assess or compare")
