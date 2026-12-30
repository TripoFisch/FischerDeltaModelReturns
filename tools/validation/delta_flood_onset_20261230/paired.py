"""Apply the frozen earlier comparison to restored parallel visits."""

import sys
from pathlib import Path

import benches
from development import compute, save, score
from simultaneous import assembled


def combined(cache):
    records = assembled(cache)
    for r in records.values():
        if r["status"] == "combined":
            r["status"] = "test"
    return records


def replay(cache, out):
    rows = combined(cache)
    preds, _ = compute(rows)
    filters = {
        "all": lambda r: True,
        "pairs": lambda r: r["components"] == 2,
        "pair_aligned": lambda r: r.get("aligned", False),
        "pair_reliable": lambda r: (
            r["components"] == 2 and r["rating"] in ("Fair", "Good")
        ),
        "closure": benches.checked,
        "reliable": lambda r: r["rating"] in ("Fair", "Good"),
        "pair_closure": lambda r: r["components"] == 2 and benches.checked(r),
    }
    metrics = {
        k: score(rows, preds, [i for i in preds if f(rows[i])])
        for k, f in filters.items()
    }
    save(
        out,
        "paired.json",
        {
            "scores": metrics,
            "new": {i: p for i, p in preds.items() if rows[i]["components"] == 2},
        },
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions")
    replay(Path(sys.argv[1]), Path(sys.argv[2]))
