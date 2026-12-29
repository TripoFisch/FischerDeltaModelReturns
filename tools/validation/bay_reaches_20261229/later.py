"""Long integration and finite occupied-volume controls for the field matrix."""

from lateral import (
    HERE,
    SCR,
    advance,
    ct,
    np,
    parameters,
    pd,
    sys,
    test,
    world,
)


def run(dx, law, start, end):
    original = world.test
    long = law in ("srange", "trange")

    def process(r, g, more, it):
        return original(r, g, more, it, cycles=640 if long else 160)

    world.test = process
    outputs = []
    kernel = ct.CDLL(str(SCR / "finite.so")).exchange
    kernel.argtypes = advance.argtypes
    kernel.restype = advance.restype
    import lateral

    lateral.advance = kernel
    prior = pd.read_csv(
        HERE / f"lateral-{dx}-{'trange' if law == 'trange' else 'srange'}.csv"
    ).set_index("case")
    for r in world.tables().itertuples():
        if r.case < start or r.case > end:
            continue
        meta = {}

        def modified(row, key, grid, h, q, w):
            tp, tau, coef, store, avg = parameters(
                row, law if long else "srange", grid, h, q, w
            )
            if long:
                return tp, tau, coef, store, avg
            # Retain a fixed smaller pocket over the entire tide. Energy
            # limits storage to the fraction displaced by reversing speed.
            u = (q[:, 1:] + q[:, :-1]) / (2 * avg)
            if law == "energetic":
                store *= u.var(0) / np.maximum((u**2).mean(0), 1.0e-15)
            else:
                assert law == "mixed"
                total = store.copy()
                store = np.minimum(avg * 0.025, store)
                left = total / np.maximum(avg - total, 1.0e-12) - store / (avg - store)
                a = left * u.var(0) * tau / 2.0
                coef = np.r_[
                    0.0, 2.0 * a[1:] * a[:-1] / np.maximum(a[1:] + a[:-1], 1.0e-16), 0.0
                ]
                tp = 3
            return tp, tau, coef, store, avg

        def evolve(*args):
            trace = args[-8]
            loops = kernel(*args)
            if loops > 0 and long:
                old = float(trace[min(160, loops) - 1, 1])
                np.testing.assert_allclose(
                    old, prior.loc[r.case, "predicted"], atol=1.0e-6, rtol=0.0
                )
                meta["prior"] = old
            return loops

        lateral.parameters = modified
        lateral.advance = evolve
        d = test(r, dx, law)
        d.update(**meta)
        outputs.append(d)
        print(r.case, d.get("fail"), d.get("cycles"), flush=True)
    pd.DataFrame(outputs).to_csv(HERE / f"later-{dx}-{law}-{start}.csv", index=False)


if __name__ == "__main__":
    run(int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
