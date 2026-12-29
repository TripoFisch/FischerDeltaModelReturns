"""Check switching artifacts and score a smooth change of estimator after day five."""

import sys
from pathlib import Path

import numpy as np
from catalog import LATER, TRACE, content, read, save
from freeze import guard
from review import compact

from collect import CAL, RECENT
from match import BANDS, fetch, same


def change(t, s, d):
    # Weights on older transition. The instrument series s and d are fixed predictions.
    h = (t - t[0]) / 3600 + 0.25

    def smooth(n):
        return 0.5 + 0.5 * np.cos(np.pi * np.clip((h - 120.0) / n, 0.0, 1.0))

    z = smooth(25.0)
    weights = {
        "smooth": z,
        "jump": (h <= 120.0).astype(float),
        "gradual": smooth(120.0),
        "equal": np.full(len(z), 0.5),
        "wrong": 1 - z,
    }
    out = {"direct": d, "normal": s}
    detail = {}
    for k, w in weights.items():
        out[k] = d + (s - d) * w[:, None]
        delta = np.diff(w)
        peak = float(np.max(abs(delta)))
        if k in ("smooth", "gradual", "wrong"):
            assert peak <= np.pi / 8 / (120.0 if k == "gradual" else 25.0)
        movement = np.abs(delta[:, None] * (s[1:] - d[1:]))
        peak_slot = [
            float(col.max()) if np.isfinite(col).all() else None for col in movement.T
        ]
        detail[k] = {"peak": peak, "transition": peak_slot}
        if k in ("smooth", "jump", "gradual"):
            np.testing.assert_allclose(
                out[k][:480], s[:480], rtol=1.0e-13, atol=1.0e-8, equal_nan=True
            )
    return out, detail


def form(mode):
    conditional = mode == "split"
    assert mode in ("split", "clock")
    stages = read("fitted.json")["cases"]
    meters = read("agreement.json")["cases"]
    hybrid = read("conditional.json")["cases"] if conditional else None
    early = read("clock.json") if conditional else None
    allow = guard()
    seals = {}
    for c in RECENT if conditional else CAL + RECENT:
        allow.clear()
        for f in (
            LATER / (c + "-match.npz"),
            Path("paired.json"),
            Path("mixture.json"),
        ):
            try:
                with f.open("rb"):
                    pass
            except PermissionError as ex:
                assert str(ex) == "blocked input"
            else:
                raise AssertionError("unsealed")
        if conditional:
            a = dict(np.load(TRACE / (c + "-clock.npz")))
            h = dict(np.load(TRACE / (c + "-conditional.npz")))
            assert content(a) == early[c]["hash"] and content(h) == hybrid[c]["hash"]
            ts = a.pop("t")
            assert np.array_equal(ts, h["t"])
            out = {k: 0.5 * (v + h["hydro"]) for k, v in a.items()}
            details = {}
        else:
            a = dict(np.load(TRACE / (c + "-agreement.npz")))
            d = dict(np.load(TRACE / (c + "-full.npz")))
            assert (
                content(a) == meters[c]["hash"]
                and content(d) == stages[c]["full"]["hash"]
            )
            ts = a["t"]
            assert np.array_equal(ts, d["t"])
            out, details = change(
                ts, a["dense"], np.where(np.isfinite(a["dense"]), d["direct"], np.nan)
            )
        out["t"] = ts
        seals[c] = {"hash": content(out), "denied": 3, "switches": details}
        np.savez(TRACE / (c + "-" + mode + ".npz"), **out)
    allow.clear()
    allow.add(Path(mode + ".json").resolve())
    save(mode, seals)


def evaluate():
    stages = read("archive.json")["cases"]
    old = {(c, j, b): d for c, j, b, n, d in read("expanded.json")["rows"]}
    scores = {
        (r["case"], r["index"], r["band"]): r for r in read("paired.json")["rows"]
    }
    results = []
    for tag in ("clock", "split"):
        for c, r in read(tag + ".json").items():
            pred = dict(np.load(TRACE / (c + "-" + tag + ".npz")))
            assert content(pred) == r["hash"]
            truth = fetch(c, stages[c])
            np.testing.assert_array_equal(pred.pop("t"), truth["t"])
            for b, (a, end) in BANDS.items():
                y = truth["y"][a:end]
                ok = np.isfinite(y)
                for j, m in enumerate(ok.T):
                    n = int(m.sum())
                    if n < 24 or not np.isfinite(pred["normal"][0, j]):
                        continue
                    rms = {
                        k: round(
                            float(np.sqrt(np.mean((v[a:end, j][m] - y[:, j][m]) ** 2))),
                            6,
                        )
                        for k, v in pred.items()
                    }
                    key = c, j, b
                    assert n == scores[key]["n"]
                    assert same(
                        rms["normal"],
                        old[key]["dense" if tag == "clock" else "dense_mean"],
                    )
                    if tag == "clock":
                        assert same(scores[key]["rms"]["direct"], rms["direct"])
                    if b == "five":
                        assert all(
                            same(rms[k], rms["normal"])
                            for k in ("smooth", "jump", "gradual")
                        )
                    results.append([tag, c, j, b, n, rms])
    compact(
        "handover",
        {"columns": ["variant", "case", "index", "band", "n", "rms"], "rows": results},
    )
    print("clock and conditional switch comparisons", len(results))


if __name__ == "__main__":
    if sys.argv[1] == "evaluate":
        evaluate()
    else:
        form(sys.argv[1])
