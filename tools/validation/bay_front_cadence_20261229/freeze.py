"""Prepare issue-by-issue histories with later reports kept outside the predictor."""

import os
import sys
from pathlib import Path

import numpy as np

from catalog import EARLY, LATER, NF, ROOT, SRC, ST, TRACE, content, read, save
from clockfit import W, ceiling, extension, restore, stand, summary

SCENARIOS = {
    "full": 0,
    "strict": 1,
    "six": 24,
    "day": 96,
    "low": 0,
    "high": 0,
    "last": 0,
    "utc7": 0,
    **{"phase" + str(i): 0 for i in range(4)},
}


def guard():
    allow = set()

    def verify(event, args):
        if event != "open" or not isinstance(args[0], (bytes, str)):
            return
        p = Path(os.fsdecode(args[0])).resolve()
        if p in allow or p.is_relative_to(TRACE) or not p.is_relative_to(ROOT):
            return
        if p == Path("freeze.json").resolve() and str(args[1]).startswith("w"):
            return
        raise PermissionError("blocked input")

    sys.addaudithook(verify)
    return allow


def issue(c, info, allow):
    permit = EARLY / f"{c}.npz"
    allow.clear()
    allow.add(permit)
    for path in (
        LATER / f"{c}.npz",
        ROOT / "input/research-archive-b.tgz",
        ST / "files" / (info["archive"] + "-1.json"),
    ):
        try:
            with path.open("rb"):
                pass
        except PermissionError as e:
            assert str(e) == "blocked input"
        else:
            raise ValueError("unsealed")
    with np.load(permit) as v:
        train = dict(v)
    assert info["train"] == content(train)
    assert np.array_equal(train["u"], train["y"], equal_nan=True)
    assert train["t"][-1] == info["end"]
    return train


def generate(c, source, stage, cut):
    slide = SCENARIOS[cut]
    stop = len(stage["t"]) - slide
    offset = -3600 if cut == "utc7" else 0
    previous = stage["t"][:stop] + offset
    values = stage["y"][:stop].copy()
    target = source["end"] + np.arange(1, NF + 1) * 900 + offset
    assert previous[-1] + (1 + slide) * 900 == target[0]
    if cut in ("low", "high"):
        values *= 0.97 if cut == "low" else 1.03
    sparse = cut.startswith("phase")
    if sparse:
        values[(previous // 900) % 4 != int(cut[-1])] = np.nan
    outputs = {}
    details = []
    for j, name in enumerate(SRC):
        x = values[:, j].copy()
        if cut == "last":
            ii = np.flatnonzero(np.isfinite(x))
            if len(ii):
                x[ii[-1]] *= 1.30
        v = x[-W:]
        w = previous[-W:]
        meta = summary(v)
        details.append(meta)
        if not meta["accepted"] or (sparse and not meta["hourly"]):
            continue
        now = stand(w, v, target, cut == "full")
        if sparse:
            results = {
                k: now[k]
                for k in ("hold", "mean", "basic", "product", "productCenter", "tied")
            }
        else:
            results = {k: a for k, a in now.items() if not k.endswith("Wave")}
            results.update(extension(v, now))
            if summary(x[-2 * W : -W])["accepted"]:
                result = stand(previous[-2 * W :], x[-2 * W :], target)
                results.update(long=result["basic"], longProduct=result["product"])
                if meta["closing"] >= 75:
                    old = stand(previous[-2 * W : -W], x[-2 * W : -W], target)
                    extra = restore(w, v, target, now, old)
                    results.update(extra)
        for label, z in results.items():
            q = ceiling(z)
            assert np.isfinite(q).all()
            if label not in outputs:
                outputs[label] = np.full((NF, len(SRC)), np.nan)
            outputs[label][:, j] = q
    outputs["time"] = target
    np.savez(TRACE / f"{c}-{cut}.npz", **outputs)
    if cut == "full":
        save_meta = details
    else:
        save_meta = [
            j
            for j in range(len(SRC))
            if "basic" in outputs and np.isfinite(outputs["basic"][0, j])
        ]
    return {
        "last": int(previous[-1]),
        "first": int(target[0]),
        "hash": content(outputs),
        "sites": save_meta,
    }


def main():
    catalog = read("catalog.json")
    allow = guard()
    seals = {}
    for c, s in catalog["cases"].items():
        record = issue(c, s, allow)
        seals[c] = {key: generate(c, s, record, key) for key in SCENARIOS}
    save("freeze", {"cases": seals, "denied": 3 * len(seals)})


if __name__ == "__main__":
    main()
