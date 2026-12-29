"""Matched cases with the original salt labeled after periodic spinup."""

from momentum import dataset, SCR, HERE, np, pd, ct, arr, P
import sys

exchange = ct.CDLL(str(SCR / "outer.so")).exchange
exchange.argtypes = (
    [ct.c_int] * 6 + [ct.c_double] * 7 + [ct.c_int] * 3 + [ct.c_double] + [arr] * 6
)
exchange.restype = ct.c_int


def run(r, grid, k, arm, repeat, pocket, separate, tail, boxes, turn, cycles=240):
    with np.load(SCR / f"rigter-{r.case}-sw{grid}.npz") as z:
        q = np.repeat(z["q"], repeat, axis=0).copy()
        h = np.ascontiguousarray(z["h"])
    ns, n = q.shape[0], h.size
    assert q.shape == (ns, n + 1)
    trace = np.zeros((cycles + tail, 18))
    stats = np.zeros(12)
    profile = np.zeros((n, k))
    hist = np.zeros((tail, ns, k, 4))
    # The tidal excursion is the positive integral of the oscillation.
    # The positive integral of the full flow vanishes under a strong river.
    volume = pocket * np.maximum(0.0, q[:, 0] - q[:, 0].mean()).mean() * P
    loops = exchange(
        n,
        ns,
        k,
        cycles,
        arm,
        1,
        r.L / n,
        P,
        r.C,
        r.delta,
        0.0003 / r.delta,
        1.0,
        volume,
        tail,
        separate,
        boxes,
        turn,
        h,
        q,
        trace,
        stats,
        profile,
        hist,
    )
    assert loops > 0, (loops, r.case)
    assert np.max(stats[[2, 3, 9, 10, 11]]) < 1.0e-5
    last = trace[loops - 1]
    lo, hi = last[:2]
    initial = stats[8]
    post = trace[loops : loops + tail]
    bycycle = hist.sum(axis=(1, 2))
    np.testing.assert_allclose(bycycle, post[:, [6, 7, 12, 13]], rtol=1e-7, atol=1.0e-6)
    traceproof = abs(initial - np.cumsum(post[:, 13] - post[:, 12]) - post[:, 11]).max()
    assert traceproof < 1.0e-5
    if not pocket and repeat == 1:
        path = HERE / f"momentum-{grid}-{k}-{arm}-1.csv"
        if path.exists():
            ref = pd.read_csv(path).set_index("case").loc[r.case]
            if ref.stable:
                np.testing.assert_allclose([lo, hi], [ref.xmin, ref.xmax], atol=1.0e-5)
    # End-of-tide fraction of the original salt still in the channel.
    remain = post[:, 11] / initial
    survivor = np.r_[1.0, remain]
    residence = np.sum(0.5 * (survivor[1:] + survivor[:-1])) * P / 86400
    exit_salt = hist[:, :, :, 3].sum(axis=2).ravel()
    departure = exit_salt.argmax() / ns * P / 86400
    count = hist.sum(axis=(0, 1))
    below = count[k // 2 :, :].sum(axis=0)
    order = np.flatnonzero(remain < 0.5)
    tag = dict(
        case=r.case,
        dx=grid,
        layers=k,
        arm=arm,
        sub=repeat,
        prism=pocket,
        per_layer=separate,
        spun=loops,
        stable=last[9] < 1.0e-6,
        err=last[9],
        dmin=lo - r.Lmin,
        dmax=hi - r.Lmax,
        dswing=hi - lo - r.Lmax + r.Lmin,
        day_mode=departure,
        censored_days=residence,
        below_half=int(order[0] + 1) if order.size else None,
        original=initial,
        initial_outside=last[14],
        gross_import=post[:, 12].sum() / initial,
        gross_export=post[:, 13].sum() / initial,
        lower_in=below[0] / count[:, 0].sum(),
        lower_out=below[3] / count[:, 3].sum(),
        tag_error=traceproof,
        old_balance=stats[9],
        sea_balance=stats[10],
        outside_tag_balance=stats[11],
        max_delta=abs(post[:, 0:2] - last[:2]).max(),
        water_error=stats[3],
        residual=stats[2],
    )
    return (
        tag,
        [
            dict(
                case=r.case,
                tide=j + 1,
                remain=v,
                outside=post[j, 15] / initial,
                gross_import=post[j, 12] / initial,
                gross_export=post[j, 13] / initial,
                front_min=post[j, 0],
                front_max=post[j, 1],
            )
            for j, v in enumerate(remain)
        ],
        count,
    )


def batch(grid, separate, boxes, turn, group):
    k, arm, repeat, pocket, tail = 8, 6, 1, 0.5, 48
    b = dataset()[1]
    index = {
        "pilot": [4, 30],
        "ALL": list(range(1, 36)),
        "check": [1, 4, 7, 13, 17, 18, 25, 30, 31, 35],
    }[group]
    agg = []
    series = []
    sections = []
    for r in b.itertuples():
        if r.case not in index:
            continue
        try:
            a, t, h = run(r, grid, k, arm, repeat, pocket, separate, tail, boxes, turn)
            a.update(divisions=boxes, replacement=turn)
            if turn == 0 and boxes == 1 and separate in (0, 1):
                ref = (
                    pd.read_csv(
                        HERE
                        / f"return-{'ALL' if grid == 500 else 'check'}-{grid}-8-6-1-50-{separate}-scores.csv"
                    )
                    .set_index("case")
                    .loc[r.case]
                )
                for field in [
                    "censored_days",
                    "gross_import",
                    "lower_in",
                    "dmax",
                    "dmin",
                ]:
                    np.testing.assert_allclose(
                        a[field], ref[field], rtol=0.0001, atol=2.0e-5
                    )
            agg.append(a)
            series.extend(t)
            for j, m in enumerate(h):
                sections.append(
                    dict(
                        case=r.case,
                        level=j,
                        entered=m[0],
                        left=m[1],
                        returned=m[2],
                        departed=m[3],
                    )
                )
            print(
                r.case,
                a["spun"],
                round(a["dmax"]),
                round(a["censored_days"], 3),
                a["tag_error"],
                flush=True,
            )
        except AssertionError as e:
            agg.append(dict(case=r.case, stable=False, fail=str(e)))
            print(r.case, "failed", str(e), flush=True)
    if group == "pilot":
        return
    key = f"outer-{group}-{grid}-{separate}-{boxes}-{int(turn * 100)}"
    for label, rows in (("scores", agg), ("age", series), ("section", sections)):
        pd.DataFrame(rows).to_csv(HERE / (key + "-" + label + ".csv"), index=False)
    print("count", len(agg), "stable", sum(u["stable"] for u in agg))


if __name__ == "__main__":
    a, b, c, d, e = sys.argv[1:]
    batch(int(a), int(b), int(c), float(d), e)
