"""Cross-estuary dispersion and reservoir brackets, not fitted to measurements."""

import ctypes as ct, sys
import world
from world import HERE, SCR, np, pd, arr, G
from world_summary import load

advance = ct.CDLL(str(SCR / "pockets.so")).exchange
advance.argtypes = (
    [ct.c_int] * 6 + [ct.c_double] * 6 + [arr] * 6 + [ct.c_int, ct.c_double, arr, arr]
)
advance.restype = ct.c_int


def parameters(r, law, grid, start, q, widths):
    omega = 2 * np.pi / r.P
    width = widths * r.B0
    delta = np.diff(q, axis=1) * (-r.P / (grid * len(q)))
    state = start + np.cumsum(delta, axis=0)
    np.testing.assert_allclose(state[-1], start, rtol=0.0, atol=1.0e-8)
    A = state.mean(0)
    depth = A / widths
    mobile = 0.5 * (q[:, 1:] + q[:, :-1]) / A
    amplitude = 0.5 * np.ptp(state, axis=0)
    variance = np.var(mobile, axis=0)
    speed = np.sqrt(np.mean(mobile**2, axis=0))
    ustar = speed * np.sqrt(G) / r.C
    ratio = amplitude / A
    tau = 1.0 / omega
    kind = 1
    dead = np.zeros_like(A)
    D = np.zeros_like(A)
    if law == "identity":
        kind = 0
    elif law in ("steady", "relax"):
        D = 0.011 * speed * speed * width**2 / (depth * ustar)
        if law == "relax":
            response = width**2 / (np.pi**2 * 0.15 * depth * ustar)
            D /= 1 + (omega * response) ** 2
    else:
        key = law[1:]
        if key == "ten":
            ratio[:] = 0.1
        elif key == "fifty":
            ratio[:] = 0.5
        elif key == "soon":
            tau *= 0.25
        elif key == "later":
            tau *= 4.0
        elif key != "range":
            raise ValueError(law)
        if law[0] == "t":
            D = ratio * variance * tau / (1 + (omega * tau) ** 2)
        else:
            assert law[0] == "s"
            kind = 2
            dead = np.minimum(A * ratio / (1 + ratio), 0.5 * state.min(0))
    assert np.isfinite(D).all() and D.min() >= 0 and (state - dead).min() > 0
    face = np.r_[0.0, 2.0 * D[:-1] * D[1:] / np.maximum(1.0e-16, D[:-1] + D[1:]), 0.0]
    return kind, tau, face, dead, A


def test(r, grid, law):
    tag = dict(law=law)

    def modify(*args):
        h, q, trace, stat, profile, widths = args[-6:]
        tp, tau, coef, store, avg = parameters(r, law, grid, h, q, widths)
        # Preserve the stage-mean depth while partitioning flow and storage.
        h0 = h - store
        mobile_width = widths * (1.0 - store / avg)
        tag.update(
            Dmax=coef.max(),
            Dmid=np.median(coef),
            tau=tau,
            immobile_m3=(store.sum() * r.B0 * grid),
            fraction=store.sum() / avg.sum(),
            peak_share=(store / avg).max(),
        )
        return advance(
            *args[:-6], h0, q, trace, stat, profile, mobile_width, tp, tau, coef, store
        )

    world.step = modify
    d = world.test(r, grid, 0.0, 6)
    d.update(**tag)
    return d


if __name__ == "__main__":
    ref = load()
    grid = int(sys.argv[1])
    frame = world.tables()
    control = ref[(ref.grid == grid) & (ref.arm == 6) & (ref.extension == 0)].set_index(
        "case"
    )
    for law in sys.argv[2:]:
        rows = []
        for r in frame.itertuples():
            d = test(r, grid, law)
            if law == "identity" and not d["fail"]:
                np.testing.assert_allclose(
                    d["predicted"],
                    control.loc[r.case, "predicted"],
                    atol=1.0e-7,
                    rtol=0,
                )
            print(
                law, r.case, d.get("fail"), d.get("cycles"), d.get("stable"), flush=True
            )
            rows.append(d)
        result = pd.DataFrame(rows)
        print(
            "summary",
            law,
            len(result.dropna(subset=["predicted"])),
            result.stable.sum(),
            result.error.abs().mean(),
            flush=True,
        )
        result.to_csv(HERE / f"lateral-{grid}-{law}.csv", index=False)
