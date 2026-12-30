import numpy as np
from frontier import STEP, Panel
from innovation_rule import context, options
from warning_clock import choose


def setup(q, site="a"):
    p = Panel("toy", site, "demo", 0, 0, q, np.arange(len(q)) * STEP)
    d = choose(p)
    return d, context(p, d)


def test_signal_independent_of_tested_sample():
    q = 200.0 + np.sin(np.arange(540) * 0.1265) * 150.0
    _, a = setup(q.copy())
    q[450:] = 1000.0
    _, b = setup(q, "b")
    for field in ("trend", "tide", "phase", "regular", "support", "coherent"):
        assert np.array_equal(
            getattr(a, field)[:450], getattr(b, field)[:450], equal_nan=True
        )


def test_linear_step_and_consensus():
    q = np.full(200, 10.0)
    q[-2:] = [12.0, 14.5]
    d, ctx = setup(q)
    assert ctx.trend[-1] == 14.0
    flags = options(ctx, d.value)
    assert flags["relative"][-1] and not flags["both"][-1]


def test_unsupported_input_never_changes():
    q = np.full(64, np.nan)
    q[-1] = 550.0
    d, ctx = setup(q)
    assert not any(v.any() for v in options(ctx, d.value).values())


def test_single_relative_excursion():
    q = np.full(64, 15.0)
    q[51] = 530.0
    d, ctx = setup(q)
    assert all(s[50] for s in options(ctx, d.value).values())
