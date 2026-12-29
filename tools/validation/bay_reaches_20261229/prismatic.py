"""Compare first repeated periodic tracer and observed flume limits."""

from rigter import dataset, HERE, SCR, B, P, np, pd
from ctypes import c_int, c_double, CDLL
import sys

arr = np.ctypeslib.ndpointer(dtype=np.float64, flags=("C_CONTIGUOUS", "ALIGNED"))
step = CDLL(str(SCR / "prismatic.so")).disperse
step.restype = c_int
step.argtypes = [c_int] * 4 + [c_double] * 7 + [arr] * 4


def trial(r, grid, law, maxcycle=160, mouth=1.0, cut=0.0003):
    file = SCR / f"rigter-{r.case}-sw{grid}.npz"
    with np.load(file) as z:
        f = np.ascontiguousarray(z["q"])
        h = np.ascontiguousarray(z["h"])
    samples, n = f.shape[0], len(h)
    assert f.shape == (samples, n + 1)
    trace = np.zeros((maxcycle, 4))
    stat = np.zeros(5)
    loops = step(
        n,
        samples,
        maxcycle,
        law,
        r.L / n,
        P,
        r.C,
        B,
        r.delta,
        cut / r.delta,
        mouth,
        h,
        f,
        trace,
        stat,
    )
    assert loops > 0, (loops, r.case)
    lo, hi, err, budget = trace[loops - 1]
    delta = abs(trace[loops - 1, :2] - trace[loops - 2, :2]).max()
    return dict(
        case=r.case,
        grid=grid,
        law=law,
        mouth=mouth,
        cutoff=cut,
        cycles=loops,
        dmin=lo - r.Lmin,
        dmax=hi - r.Lmax,
        center=0.5 * ((lo - r.Lmin) + (hi - r.Lmax)),
        swing=hi - lo - r.Lmax + r.Lmin,
        xmin=lo,
        xmax=hi,
        profile_err=err,
        step_delta=delta,
        residual=stat[2],
        lowest=stat[0],
        highest=stat[1],
        end_max=stat[3],
        cfl=stat[4],
        oldmin=trace[9, 0],
        oldmax=trace[9, 1],
        stable=(err < 1e-6),
    )


def main(grid, laws, mouth, cut, tag):
    rows = []
    a, b = dataset()
    for k in laws:
        for r in b.itertuples():
            z = trial(r, grid, k, mouth=mouth, cut=cut)
            rows.append(z)
            print(
                k, r.case, z["cycles"], round(z["xmax"]), z["profile_err"], flush=True
            )
        p = pd.DataFrame(rows)
        p.to_csv(HERE / f"rigter-{tag}{grid}.csv", index=False)
    print(
        p.groupby("law")[["dmin", "dmax", "swing", "center", "residual", "step_delta"]]
        .agg(lambda a: a.abs().mean())
        .round(5)
    )
    print(p.groupby("law").stable.sum())


if __name__ == "__main__":
    main(
        int(sys.argv[1]),
        list(map(int, sys.argv[2])),
        float(sys.argv[3]),
        float(sys.argv[4]),
        sys.argv[5],
    )
