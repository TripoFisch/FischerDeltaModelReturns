"""Conditional temperature calibration uncertainty with the same station through time."""

import itertools
from contextlib import closing
from pathlib import Path

import numpy as np
from campaign import (
    ARCHIVE,
    KEYS,
    LAYOUT,
    LOCAL,
    SOURCE,
    TARGETS,
    connect,
    digest,
    matched,
    read,
    save,
)
from clockgrid import local_state
from coolorder import signed, timed
from networklag import SITES, rebuild, setup
from thermfront import centre

ROOT = Path(__file__).resolve().parent
REFERENCE = read(ROOT / "coolwindow.json")
LEVELS = (-0.1, 0.1, 0.0)
CASES = np.array([*itertools.product((0, 1), repeat=6), (2,) * 6])
LABELS = ("daily0", "previous", "channel", "hold")


def donors(x, data):
    thermal = {}
    slow = {}
    for j, s in enumerate(SITES):
        z = x["observed"][:, TARGETS.index(s)]
        tested = [rebuild.estimate(z + delta, s, j, data) for delta in LEVELS]
        assert len({ok for v, ok in tested}) == 1
        values = np.array([p for p, _ in tested])
        thermal[s] = values[CASES[:, j]]
        if tested[-1][1]:
            low = np.array([centre(v) for v in values])
            slow[LAYOUT[s]["channel"]] = (low - low[:, :1])[CASES[:, j]]
    return thermal, slow


def calculate(d, db):
    meta, x, data = setup(d)
    q = signed(d, x, meta)
    weights, _ = timed(q, x["derivative"], x["depth"])
    instant, slow = donors(x, data)
    local = [
        local_state({**x, "observed": x["observed"] + shift}, 0) for shift in LEVELS
    ]
    stamps = x["times"]
    basis = REFERENCE["issues"][d]["scores"]
    controls = {}
    for j, s in enumerate(TARGETS):
        _, obs = matched(db, s, meta["issue"], stamps)
        assert (obs is not None) == (s in basis)
        if obs is None:
            continue
        idx, y, held = obs
        signals = np.stack([v for k, v in slow.items() if k != LAYOUT[s]["channel"]])
        assert len(signals) >= 3
        change = np.median(np.diff(signals, axis=2), axis=0)
        shifts = np.zeros_like(signals[0])
        memory = x["remaining"][:, j]
        assert min(memory) > 0
        shifts[:, 1:] = np.cumsum(change / memory[None, 1:], axis=1) * memory[None, 1:]
        ch = x["temperature"][:, j]
        damp = weights["rolling"][:, j]
        if s in SITES:
            scenario = [CASES[:, SITES.index(s)]]
        else:
            scenario = [np.r_[np.full(64, k), 2] for k in (0, 1)]
        metrics = {"all": [], "days_8_14": []}
        reference = {}
        for which in scenario:
            b = np.array([a[s][0] for a in local])[which, None]
            np.testing.assert_allclose(
                b[:, 0], held[0] + np.array(LEVELS)[which], atol=1.0e-10, rtol=0
            )
            harmonics = np.array([a[s][1] for a in local])[which]
            np.testing.assert_allclose(
                harmonics - harmonics[-1], 0.0, atol=1.0e-10, rtol=0
            )
            point = ch + damp * (b + harmonics + shifts - ch)
            if s in SITES:
                old = instant[s]
            else:
                fast = ch - centre(ch)
                projected = b + fast - fast[0] + np.median(signals, axis=0)
                old = ch + memory * (projected - ch)
            model = np.broadcast_to(ch, point.shape)
            hold = np.broadcast_to(b, point.shape)
            error = np.stack(
                [
                    r[:, idx] - y - np.array(LEVELS)[which, None]
                    for r in (point, old, model, hold)
                ]
            )
            for key, keep in (
                ("all", np.ones(len(idx), bool)),
                ("days_8_14", stamps[idx] > meta["issue"] + 7 * 86400),
            ):
                assert int(keep.sum()) == basis[s][key][0]
                values = np.sqrt(np.mean(error[:, :, keep] ** 2, axis=2))
                reference[key] = values[:, -1].tolist()
                prior = dict(zip(REFERENCE["methods"], basis[s][key][1:], strict=True))
                for term, r in zip(LABELS, values[:, -1], strict=True):
                    assert abs(prior[term] - r) < 1e-5, (s, term, prior[term], r)
                metrics[key].append((values[0, :-1] - values[1:, :-1]).T)
        controls[s] = {
            "reference": reference,
            "differences": {k: np.array(v) for k, v in metrics.items()},
        }
    return controls


def run():
    assert digest(SOURCE) == ARCHIVE
    data = {
        "archive": ARCHIVE,
        "sign_order": list(SITES),
        "comparisons": LABELS[1:],
        "cases": 64,
        "controls": {},
        "site_differences": {},
    }
    with closing(connect(SOURCE)) as db:
        for d in KEYS:
            current = calculate(d, db)
            data["controls"][d] = {s: v["reference"] for s, v in current.items()}
            for earlier in (False, True):
                subset = {s: v for s, v in current.items() if (s in SITES) == earlier}
                for s, row in subset.items():
                    out = data["site_differences"].setdefault(s, {})
                    for b, v in row["differences"].items():
                        out[b] = out.get(b, 0.0) + v / (len(KEYS) * len(subset))
            print(d, flush=True)
    for row in data["site_differences"].values():
        for b, v in row.items():
            row[b] = np.round(v, 11).tolist()
    save(LOCAL / "cooloffset.json", data)


if __name__ == "__main__":
    run()
