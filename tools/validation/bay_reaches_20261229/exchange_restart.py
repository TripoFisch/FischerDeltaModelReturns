"""Restart and forecast both run with the same tracer transport clock."""

from pairclock import (
    HERE,
    Path,
    SCR,
    digest,
    history,
    json,
    local,
    np,
    package,
    patch,
    save,
    sc,
    sp,
    sys,
)
import warm, admit, passage, water_weights, stability
from tempfile import TemporaryDirectory


def derive(c, st, d, points, cells, west):
    i, clock = st[3], st[6]
    np.savez(
        d / (c + "-prelocation.npz"),
        points=points,
        cells=cells,
        t=clock[i - 300 : i + 1],
    )
    computed = []

    def keep(key, case, state, obs, options, stats):
        assert case == c
        computed.append(options["floatmedhalf"])

    with (
        patch.object(admit, "history", lambda _: (st, None)),
        patch.object(water_weights, "SCR", d),
        # Intermediate calibration diagnostics must stay inside this isolated start.
        patch.object(__import__("region_review"), "HERE", d),
        patch.object(admit, "SCR", d),
        patch.object(passage, "pack", keep),
    ):
        passage.prepare(c)
    (signal,) = computed
    with np.load(SCR / (c + "-antecedents.npz")) as f:
        obs = f["E"]
        assert (
            digest(obs)
            == json.loads((HERE / "mud-antecedents.json").read_bytes())[c]["E"]
        )
    options, stats = stability.fields(st, signal * 0, obs, west, ["ref"])
    return signal + (1.0 - signal[1]) * options["leastref"]


def snapshot(tr):
    # Advance is a method belonging to this instance only.
    for key in ("_advance",):
        if key in tr.__dict__:
            delattr(tr, key)
    return warm.solve.snapshot(tr)


def rerun(c):
    old, proof = history(c)
    ow, _, _, i, stop, oldtr, clock, stations, unused, oldh, stored = old
    loc = json.loads((HERE / (c + "-blind-map.json")).read_bytes())["points"]
    assert loc == sp.loc
    base = package(c)
    expected = warm.check(base)

    def compare(
        w,
        src,
        g,
        first,
        last,
        initial,
        origin,
        cfg,
        given,
        held,
        analysis,
        verification,
    ):
        assert (
            given == stations
            and len(held) == 8
            and first == 0
            and origin == clock[i]
            and last == stop
        )
        for key in ["flow", "volume", "pool_volume", "opening_flow"]:
            np.testing.assert_array_equal(getattr(w, key), getattr(ow, key))
        np.testing.assert_array_equal(analysis[i - 300 : i + 1], stored)
        pos, order = sp.point(c, g, given, held)
        assert len(pos) == 47
        westpos = pos[43:]
        for mode, prefix in [
            ("econtrol", "restartbase"),
            ("twothirds", "restartstrong"),
            ("exact", "restartlocal"),
        ]:
            tr = warm.solve.snapshot(initial)
            timing = local(tr, mode)
            hs = []
            p = []
            cells = []
            west = []

            def record(k, a, *_):
                if k > i - 2016:
                    west.append([a.at(j, x) for _, j, x in westpos])
                if k >= i - 300:
                    hs.append(warm.means(a))
                    p.append([a.at(j, x) for _, j, x in given])
                    cells.append(
                        [a.at(j, x, operator="channel_cell") for _, j, x in given]
                    )

            _, _, tr, b = warm.qd.run(
                w, src, g, 0, i, [], every=last + 1, start=tr, tally=record
            )
            hist = np.array(hs)
            assert len(west) == 2016 and len(hist) == 301 and np.isfinite(hist).all()
            if mode == "econtrol":
                np.testing.assert_array_equal(hist, oldh)
                np.testing.assert_array_equal(oldtr.c, tr.c)
                with np.load(SCR / (c + "-mud-past.npz")) as f:
                    np.testing.assert_array_equal(west, f["sample"])
            st = (w, src, g, i, last, snapshot(tr), clock, given, held, hist, stored)
            with TemporaryDirectory(dir=SCR) as d:
                full = derive(
                    c, st, Path(d), np.asarray(p), np.asarray(cells), np.asarray(west)
                )
            with np.load(SCR / "twotides" / (c + "-weights.npz")) as f:
                known = f["medflow"]
                if mode == "econtrol":
                    np.testing.assert_array_equal(full, known)
            levels = np.max(abs(hist[-1] - oldh[-1]))
            for kind, a in [("bare", full * 0), ("recent", full), ("fixed", known)]:
                tag = prefix + kind
                v = warm.solve.snapshot(st[5])
                start = v.c.copy()
                _info = sc.research_start.initialize(
                    sc.rt.western.CFG,
                    g,
                    w,
                    v,
                    i,
                    clock[i - 300 : i + 1],
                    hist,
                    given,
                    stored,
                )
                before = v.mass()
                u, weight = a
                correction = sc.project(
                    u - weight * (v.c - start), weight, v.v, v.c, ""
                )
                amount = v.v @ correction
                v.c[:] += correction
                v.added += amount
                closure = abs(v.mass() - before - amount) / max(before, 1.0)
                assert closure < 1e-10 and v.c.min() >= 0
                steps = local(v, mode)
                low = np.inf

                def inspect(k, z, *_):
                    nonlocal low
                    for vals in [z.c, z.cp, z.cn, *z.cb]:
                        if len(vals):
                            assert np.isfinite(vals).all()
                            low = min(low, vals.min())

                rr, y, out, final = warm.qd.run(
                    w, src, g, i, last, pos, every=3, start=v, tally=inspect
                )
                data = sc.rt.validate(c, old, proof, rr, y, final, low)
                previous = {
                    "econtrol": "medflow",
                    "twothirds": "medtwothirds",
                    "exact": "medexact",
                }[mode]
                with np.load(SCR / (c + "-" + previous + ".npz")) as f:
                    diff = float(np.max(abs(y[:, :43] - f["y"])))
                    if mode == "econtrol" and kind != "bare":
                        assert diff == 0.0
                        np.testing.assert_array_equal(y[:, 43:], f["western"])
                if mode == "econtrol" and kind == "bare":
                    with np.load(sc.rt.HERE / (c + "-margin.npz")) as f:
                        np.testing.assert_array_equal(y[:, :43], f["y"])
                data.update(
                    steps=steps,
                    earlier=timing,
                    warm_budget=b,
                    warm_change=levels,
                    issue=closure,
                    system=warm.driver.state_digest(st[5]),
                    shift=digest(a),
                    delta=amount,
                    earlier_gap=diff,
                    change=np.max(abs(full - known)),
                )
                save(c + "-" + tag + "-trial.json", data)
                np.savez_compressed(
                    SCR / (c + "-" + tag + ".npz"),
                    t=clock[rr],
                    y=y[:, :43],
                    western=y[:, 43:],
                )
                print(c, tag, levels, diff, flush=True)
        return {}

    sparse = c == "nov19"
    cfg = (
        {}
        if sparse
        else dict(
            origin=int(clock[i]),
            end=int(clock[-1]),
            warmup_days=7,
            conditional_observed_boundaries=True,
        )
    )
    folder = "20261119T1200Z-asof" if sparse else "run"
    with patch.object(warm.driver, "paired", compare):
        warm.driver.run(
            base / "region",
            base / folder,
            base / "gauges.sqlite",
            "own",
            21,
            dsstool=base / "runtime/dsstool",
            **cfg,
        )
    assert warm.check(base) == expected


if __name__ == "__main__":
    rerun(sys.argv[1])
