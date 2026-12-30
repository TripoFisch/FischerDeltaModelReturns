import numpy as np
from frontier import STEP, Panel
from gated_comparison import switched
from phase_projection import predict
from wave_gate import coefficient, detect, prior_gates


def test_length_and_sign_of_similarity():
    v = np.array([[3.0, 4.0]])
    assert coefficient(v, v)[0] == 1.0
    assert coefficient(v, -v)[0] == -1.0
    assert coefficient(v, 2 * v)[0] == 0.8
    assert coefficient(0 * v, 0 * v)[0] == 0.0


def test_deadband_and_shifted_wave():
    w = 100.0 + np.array([0.0, 30.0, 0.0, -30.0, 0.0, 30.0, 0.0, -30.0, 0.0])
    evidence = np.tile(w, (3, 5, 1))
    evidence[:, 3:] = 200.0 - w
    evidence[1] += 1000.0
    evidence[2, :, 3:5] = np.nan
    m = detect(evidence)
    assert m["repeat"].tolist() == [True, True, False]
    assert m["clock_choice"].tolist() == [True, False, False]
    z = detect(np.tile(w, (1, 5, 1)))
    assert z["energetic"][0] and not z["clock_choice"][0]


def test_steady_release_cannot_pass_oscillation():
    q = detect(np.tile(np.arange(9.0), (2, 5, 1)))
    assert q["repeat"].all() and not q["energetic"].any()


def test_future_and_label_blind():
    def run(x, site):
        p = Panel("day", site, "river", 0, 0, x, np.arange(len(x)) * STEP)
        fc = predict(p, None)
        gate = prior_gates(p, fc.d.front)
        return gate, switched(fc, gate)

    x = 150.0 + np.sin(np.arange(510) * 2 * np.pi / 49.66) * 150
    a, fc = run(x.copy(), "one")
    x[421:] = np.nan
    b, new = run(x, "other")
    assert a["energetic"][419]
    for k in b:
        assert np.array_equal(a[k][:420], b[k])
    for k, v in fc.path.items():
        assert np.array_equal(v[:420], new.path[k])
