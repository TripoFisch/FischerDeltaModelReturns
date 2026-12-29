"""Repeat the measured Delft cases using the frozen water and observation rule."""

import ctypes as ct
import json
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import momentum as original
from momentum import HERE, SCR, dataset, np, pd, solve

MATERIAL = ct.CDLL(str(SCR / "convective.so")).exchange
MATERIAL.argtypes = original.step.argtypes
MATERIAL.restype = ct.c_int
WITNESS = [1, 4, 7, 13, 17, 25, 30, 31, 35]


def split(n, ns, *args):
    row = list(args)
    # Each flux is constant over its recorded interval. Split its duration
    # without changing velocity or imposing a new boundary interpolation.
    row[-4] = np.ascontiguousarray(np.repeat(row[-4], 2, axis=0))
    return MATERIAL(n, ns * 2, *row)


def check():
    r = list(dataset()[1].itertuples())[3]
    base = solve(r, 500, 8, 6)
    original.step = MATERIAL
    copy = solve(r, 500, 8, 6)
    for f in ("xmin", "xmax", "incoming", "outgoing", "steps"):
        np.testing.assert_allclose(copy[f], base[f], rtol=1e-10, atol=1e-7)
    rows = []
    for k in [6, 10, 11, 12, 13]:
        row = solve(r, 500, 8, k, sea=0)
        assert row["highest"] == 0
        rows.append(dict(**row, test="fresh"))
        row = solve(r, 500, 8, k, contrast=0)
        rows.append(dict(**row, test="neutral"))
    pd.DataFrame(rows).to_csv(HERE / "departure-limits.csv", index=False)
    print(json.dumps(dict(case=int(r.case), nominal=copy["xmax"], old=base["xmax"])))


def trial(item):
    r, grid, method = item
    row = dict(case=r.case, grid=grid, k=8, arm=method)
    try:
        row.update(solve(r, grid, 8, method), failure="")
        assert 0 <= row["cfl"] < 0.451
    except AssertionError as exc:
        row["failure"] = str(exc) or "flux or stability test"
    return row


def run(grid, half, workers, arms):
    d = dataset()[1]
    assert (
        len(d) == 35
        and grid in (125, 250, 500)
        and half in (0, 1)
        and 1 <= workers <= 6
    )
    original.step = split if half else MATERIAL
    jobs = [
        (r, grid, k)
        for r in d.itertuples()
        if grid == 500 or (grid == 250 and not half) or r.case in WITNESS
        for k in arms
    ]
    basename = f"departure-{grid}-{'half' if half else 'full'}.csv"
    results = []
    start = time.time()
    with ThreadPoolExecutor(max_workers=workers) as ex:
        pending = [ex.submit(trial, item) for item in jobs]
        for f in as_completed(pending):
            row = f.result()
            results.append(row)
            pd.DataFrame(results).sort_values(["case", "arm"]).to_csv(
                HERE / basename, index=False
            )
            print(
                len(results),
                len(jobs),
                row["case"],
                row["arm"],
                row["failure"],
                int(time.time() - start),
                flush=True,
            )


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check()
    else:
        run(
            int(sys.argv[1]),
            int(sys.argv[2]),
            int(sys.argv[3]),
            [int(x) for x in sys.argv[4:]],
        )
