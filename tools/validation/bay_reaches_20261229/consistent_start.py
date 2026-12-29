"""Restart and forecast both run with the same tracer transport clock."""

from pairclock import (
    HERE,
    Path,
    SCR,
    digest,
    json,
    local,
    np,
    patch,
    save,
    sep,
    sp,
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
    times = clock[1 : i + 1]
    obs = np.asarray(
        [
            stability.array(stability.readings("prior", "E", site)[1], times)
            for site in ("SNC", "CYG")
        ]
    ).T
    options, _ = stability.fields(st, signal * 0, obs, west, ["ref"])
    return signal + (1.0 - signal[1]) * options["leastref"]


def snapshot(tr):
    # Advance is a method belonging to this instance only.
    for key in ("_advance",):
        if key in tr.__dict__:
            delattr(tr, key)
    return warm.solve.snapshot(tr)


def rerun(c):
    import pickle

    old = sep.archived()
    w, src, g, i, last, oldtr, clock, given, held, oldh, stored = old
    receipt = json.loads((HERE / "september-launch.json").read_bytes())
    path = sep.D / "legacy.cache"
    assert warm.sha(path) == receipt["legacy"]
    with path.open("rb") as f:
        _, initial = pickle.load(f)
    pos, order = sp.point(c, g, given, held)
    assert len(pos) == 47
    westpos = pos[43:]
    summary = {}
    for mode in ("econtrol", "twothirds"):
        tr = warm.solve.snapshot(initial)
        timing = local(tr, mode)
        hs = []
        p = []
        cells = []
        west = []

        def record(k, a, *_):
            if k > 0:
                west.append([a.at(j, x) for _, j, x in westpos])
            if k >= i - 300:
                hs.append(warm.means(a))
                p.append([a.at(j, x) for _, j, x in given])
                cells.append([a.at(j, x, operator="channel_cell") for _, j, x in given])

        _, _, tr, b = warm.qd.run(
            w, src, g, 0, i, [], every=last + 1, start=tr, tally=record
        )
        hist = np.array(hs)
        assert len(west) == 2016 and len(hist) == 301 and np.isfinite(hist).all()
        assert abs(b["unaccounted"]) / b["mass_start"] < 1.0e-6
        if mode == "econtrol":
            np.testing.assert_array_equal(hist, oldh)
            np.testing.assert_array_equal(oldtr.c, tr.c)
            assert digest(np.array(west)) == receipt["west"]
        st = (w, src, g, i, last, snapshot(tr), clock, given, held, hist, stored)
        with TemporaryDirectory(dir=SCR) as d:
            full = derive(
                c, st, Path(d), np.asarray(p), np.asarray(cells), np.asarray(west)
            )
        with np.load(SCR / "twotides" / (c + "-weights.npz")) as f:
            known = f["medflow"]
            if mode == "econtrol":
                np.testing.assert_array_equal(full, known)
        print(mode, "warmup", np.max(abs(full - known)), flush=True)
        for kind, a in (("recent", full), ("fixed", known)):
            key = mode + kind
            native = warm.qd.run
            steps = []

            def track(*args, **kw):
                steps.append(local(kw["start"], mode))
                return native(*args, **kw)

            with patch.object(warm.qd, "run", track):
                forecast, report = sp.forecast(st, c, key, a)
            if mode == "econtrol":
                with np.load(sep.D / "medflow-prediction.npz") as archive:
                    np.testing.assert_array_equal(forecast, archive["forecast"])
            assert len(steps) == 1
            np.savez_compressed(sep.D / (key + "-consistent.npz"), y=forecast)
            summary[key] = dict(
                report=report, warm=b, timing=timing, steps=steps[0], shape=digest(a)
            )
            print(key, flush=True)
    save("consistent-september.json", summary)


if __name__ == "__main__":
    rerun("sep18")
