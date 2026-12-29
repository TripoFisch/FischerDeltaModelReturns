"""Select one summer rule and evaluate later hours without new tuning."""

import sys

import fdmr_py as f
import numpy as np

from pw_lock import selected, verify
from pw_models import CONTROLS, adaptive, bio, filtered, forecasts, saturation
from pw_route import DEPTH, plug
from pw_score import (
    MECHANISM,
    assess,
    bands,
    comparison,
    coverage,
    events,
    pick,
    safeguards,
    subset,
)
from pw_source import DAY, OX, SETS, H, read, samples, save


def tests():
    # No advective change in a steady, saturated, uniform pool.
    shape = (3, 2, 2, 48)
    x = np.zeros(shape)
    x[:, :, 0] = np.array([8.0, 14.0, 19.0])[:, None, None]
    x[:, :, 1] = saturation(x[:, :, 0])
    base = forecasts(x, 0)
    errs = {}
    for i, q in enumerate(("T", "O")):
        errs[q] = max(np.max(abs(p - x[:, 0, i, -1:])) for p in base[q].values())
        assert errs[q] < 1.0e-9
    # A positive lag transfers a pre-launch upstream pulse forward.
    r = np.arange(48)[None, :]
    assert filtered(r, plug(7.0), 7).tolist() == [list(range(40, 48))]
    # Verify the reduced native calculation along a varying trajectory.
    rng = np.random.default_rng(1729)
    t = rng.uniform(7.0, 24.0, (2, 336))
    initial = np.array([8.0, 12.0])
    native = []
    for h in (3.0, DEPTH):
        for u in (0.10, 0.17, 0.25):
            calc = bio(t, initial, u, h)
            truth = np.empty_like(calc)
            for row, d in enumerate(initial):
                for i, a in enumerate(t[row]):
                    d = f.bio_step_dissolved_oxygen(float(d), float(a), u, h, 0.0, H)
                    truth[row, i] = d
            native.append(np.max(abs(calc - truth)))
    assert max(native) < 1.0e-9, native
    # A change entirely at the upper station cannot affect held readings.
    moved = x.copy()
    moved[:, 1, 0, -3:] += 0.5
    test = forecasts(moved, 0)
    for q in ("T", "O"):
        for k in CONTROLS:
            np.testing.assert_array_equal(test[q][k], base[q][k])
    # The pulse adds 1.5 degree-hours across the last day. Removing
    # this measured mean and relaxing the launch offset gives a known
    # response, including the negative adjustment before hour five.
    h = np.arange(1, 8)
    expected = 0.5 * (h >= 5) - (1.5 / 24) * (1 - np.exp(-h / 24))
    error = test["T"]["plug_anchor"][:, :7] - base["T"]["plug_anchor"][:, :7] - expected
    assert np.max(abs(error)) < 1e-12
    errs["anchor"] = np.max(abs(error))
    save("synthetic", {"uniform": errs, "native": native, "pulse_hours": 7})


def calendar_subset(t):
    # Use the first eligible launch and then the next eligible launch
    # whose entire forecast does not overlap the last accepted start.
    keep = []
    for i, h in enumerate(t[:, 0]):
        if not keep or h - t[keep[-1], 0] >= 14 * DAY:
            keep.append(i)
    return np.array(keep, dtype=int)


def select(f, target, times, meta):
    criteria = comparison(f, target)
    winners = pick(criteria)
    manual = {
        "selected": winners,
        "mechanism": MECHANISM,
        "hours": 12,
        "calendar": SETS[0],
        "n": len(f["T"]["hold"]),
    }
    save("manual", manual)
    save("bands", bands(subset(f, winners), target))


def stress(tag, x, y, age, selected_names):
    out = {}
    for mode in ("civil", "embargo", "strict"):
        h, z, _, d = samples(tag, mode)
        f = subset(forecasts(h, d["age"]), selected_names)
        score = comparison(f, z)
        out[mode] = {
            "issued": len(h),
            "kept": d["kept"],
            "scores": score,
            "gate": assess(score, selected_names),
        }
    for i, site in enumerate(("lower", "upper")):
        for j, dose in enumerate(("temp", "oxygen")):
            for delta in (-0.3, 0.3):
                altered = x.copy()
                altered[:, i, j] += delta
                f = subset(forecasts(altered, age), selected_names)
                score = comparison(f, y)
                out[f"{site}_{dose}_{delta}"] = {
                    "issued": len(x),
                    "scores": score,
                    "gate": assess(score, selected_names),
                }
    return out


def evaluate(tag):
    verify()
    if tag != SETS[0]:
        selected()
    x, y, t, m = samples(tag, "base")
    assert m["n"] == len(x)
    if tag.startswith("summer"):
        prior = read("support-" + tag[-4:], OX)["support"]
        assert m["kept"] == prior["kept"]
    f = forecasts(x, m["age"])
    if tag == SETS[0]:
        select(f, y, t, m)
    choice = read("manual")["selected"]
    score = comparison(f, y)
    reduced = subset(f, choice)
    test = calendar_subset(t)
    reverse = forecasts(x[:, ::-1], m["age"])
    rev_target = y[:, ::-1]
    reg = adaptive(x[:, :, 0], x[:, :, 1]) @ np.arange(48)
    quality = {
        "lags": reg.tolist(),
        "separate": test.tolist(),
        "independent": comparison(
            {q: {k: v[test] for k, v in group.items()} for q, group in reduced.items()},
            y[test],
        ),
        "reverse": comparison(reverse, rev_target),
        "ranges": {
            q: [
                min(v.min() for v in table.values()),
                max(v.max() for v in table.values()),
            ]
            if len(x)
            else []
            for q, table in f.items()
        },
    }
    variations = stress(tag, x, y, m["age"], choice)
    alerts = events(reduced, y, t, choice)
    main = assess(score, choice)
    gate = {
        "selected": choice,
        "criteria": main,
        "alerts": safeguards(alerts),
        "short_ok": {
            q: main[q]["short_better"]
            and all(
                variations[k]["gate"][q]["short_better"] for k in ("civil", "embargo")
            )
            for q in choice
        },
        "mechanism": assess(score, {q: MECHANISM for q in choice}),
    }
    for kind, record in (
        ("audit", m),
        ("scores", score),
        ("stress", variations),
        ("quality", quality),
        ("exposure", alerts),
        ("decision", gate),
        ("interval", coverage(reduced, y, read("bands"))),
    ):
        save(kind + "-" + tag, record)
    print(tag, len(x), choice, gate["short_ok"], flush=True)


if __name__ == "__main__":
    key = sys.argv[1]
    if key == "tests":
        tests()
    else:
        assert key in SETS
        evaluate(key)
