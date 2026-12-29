"""A fixed-flow check of the tracer transport induced by vertical shear."""

import ctypes as ct
import sys
from rigter import HERE, SCR, dataset, np, pd, P

arr = np.ctypeslib.ndpointer(dtype=np.float64, flags=("C_CONTIGUOUS", "ALIGNED"))
step = ct.CDLL(str(SCR / "momentum.so")).exchange
step.argtypes = [ct.c_int] * 6 + [ct.c_double] * 6 + [arr] * 5
step.restype = ct.c_int


def solve(r, grid, k, arm, order=1, cycles=160, sea=1.0, contrast=None, save=False):
    with np.load(SCR / f"rigter-{r.case}-sw{grid}.npz") as z:
        q = np.ascontiguousarray(z["q"])
        h = np.ascontiguousarray(z["h"])
    ns, n = q.shape[0], h.size
    assert q.shape == (ns, n + 1)
    trace = np.zeros((cycles, 11))
    stat = np.zeros(8)
    profile = np.zeros((n, k))
    buoy = r.delta if contrast is None else contrast
    loops = step(
        n,
        ns,
        k,
        cycles,
        arm,
        order,
        r.L / n,
        P,
        r.C,
        buoy,
        0.0003 / r.delta,
        sea,
        h,
        q,
        trace,
        stat,
        profile,
    )
    assert loops > 0, (loops, r.case)
    lo, hi, bmn, bmx, tmn, tmx, entered, left, counter, err, change = trace[loops - 1]
    assert stat[2] < 1e-5 and stat[3] < 1e-7 and stat[5] < 0.451
    if save:
        np.savez(
            SCR / f"momentum-{r.case}-{grid}-{k}-{arm}-{order}.npz",
            profile=profile,
            history=trace[:loops],
        )
    return dict(
        case=r.case,
        grid=grid,
        k=k,
        arm=arm,
        order=order,
        sea=sea,
        cycles=loops,
        dmin=lo - r.Lmin,
        dmax=hi - r.Lmax,
        center=0.5 * ((lo - r.Lmin) + (hi - r.Lmax)),
        swing=hi - lo - r.Lmax + r.Lmin,
        xmin=lo,
        xmax=hi,
        profile_err=err,
        lower_min=bmn,
        lower_max=bmx,
        upper_min=tmn,
        upper_max=tmx,
        incoming=entered,
        outgoing=left,
        counter=counter,
        residual=stat[2],
        qerr=stat[3],
        lowest=stat[0],
        highest=stat[1],
        end_max=stat[4],
        cfl=stat[5],
        gradient=stat[6],
        steps=stat[7],
        step_delta=abs(trace[loops - 1, :2] - trace[loops - 2, :2]).max(),
        stable=bool(err < 1e-6),
    )


def batch(grid, k, arms, order=1):
    a, b = dataset()
    for arm in arms:
        rows = []
        for r in b.itertuples():
            try:
                v = solve(
                    r,
                    grid,
                    k,
                    int(arm),
                    order,
                    save=r.case in (1, 4, 7, 13, 17, 25, 30, 31, 35),
                )
                v["fail"] = ""
            except AssertionError as exc:
                print("failure", r.case, k, arm, str(exc), flush=True)
                rows.append(
                    dict(
                        case=r.case,
                        grid=grid,
                        k=k,
                        arm=arm,
                        order=order,
                        fail=str(exc),
                        stable=False,
                    )
                )
                continue
            print(
                arm,
                r.case,
                v["cycles"],
                round(v["xmax"]),
                round(v["profile_err"], 8),
                v["steps"],
                flush=True,
            )
            rows.append(v)
        a = pd.DataFrame(rows)
        if "dmin" in a:
            print(
                a[["dmin", "dmax", "swing", "center", "residual"]].abs().mean(),
                a.stable.sum(),
                flush=True,
            )
        a.to_csv(HERE / f"momentum-{grid}-{k}-{arm}-{order}.csv", index=False)


def check():
    a, b = dataset()
    r = list(b.itertuples())[3]
    assert r.case == 4
    for k in (2, 4, 8):
        x = solve(r, 500, k, 3, sea=0)
        assert x["highest"] == 0
        y = solve(r, 500, k, 2, contrast=0)
        z = solve(r, 500, k, 1)
        for f in ["xmin", "xmax", "incoming", "outgoing"]:
            assert abs(y[f] - z[f]) < 1.0e-8
        x = solve(r, 500, k, 3)
        print(k, x, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check()
    else:
        batch(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]))
