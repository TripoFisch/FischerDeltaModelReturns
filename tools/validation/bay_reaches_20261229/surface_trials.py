"""Compare the mixing variants in the 35 distinct physical trials."""

import ctypes as ct
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed

import momentum
from departure import HERE, SCR, dataset, np, pd, solve, trial


def run(grid, workers):
    trials = dataset()[1]
    assert len(trials) == 35 and grid in (250, 500) and 1 <= workers <= 6
    kernel = ct.CDLL(str(SCR / "surface.so")).exchange
    kernel.argtypes = momentum.step.argtypes
    kernel.restype = ct.c_int
    momentum.step = kernel
    r = list(trials.itertuples())[3]
    base = pd.read_csv(HERE / f"departure-{grid}-full.csv")
    for k in [6, 10]:
        y = solve(r, grid, 8, k)
        x = base[(base.case == r.case) & (base.arm == k)].iloc[0]
        for name in ("xmin", "xmax", "incoming", "outgoing"):
            np.testing.assert_allclose(x[name], y[name], rtol=1e-10, atol=1e-7)
    if grid == 500:
        controls = []
        for k in range(20, 29):
            x = solve(r, grid, 8, k, sea=0)
            assert x["highest"] == 0
            controls.append(dict(**x, test="fresh"))
            controls.append(dict(**solve(r, grid, 8, k, contrast=0), test="neutral"))
        pd.DataFrame(controls).to_csv(HERE / "surface-limits.csv", index=False)
    jobs = [(r, grid, arm) for r in trials.itertuples() for arm in range(20, 29)]
    rows = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        pending = [pool.submit(trial, item) for item in jobs]
        for f in as_completed(pending):
            x = f.result()
            rows.append(x)
            if len(rows) % 5 == 0:
                pd.DataFrame(rows).sort_values(["case", "arm"]).to_csv(
                    HERE / f"surface-{grid}.csv", index=False
                )
                print(grid, len(rows), len(jobs), flush=True)


if __name__ == "__main__":
    run(int(sys.argv[1]), int(sys.argv[2]))
