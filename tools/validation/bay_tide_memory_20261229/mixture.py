"""Separate historical midpoint controls from the effects of changing either component."""

import os
import sys
from pathlib import Path

import numpy as np
from catalog import EARLY, LATER, TRACE, content, read, save
from freeze import guard
from frozen import local
from review import compact

from collect import C37, RECENT
from match import BANDS, fetch, same

C36 = Path(os.environ["C36"])


def previous():
    archive = read("archive.json")["cases"]
    mix = read("conditional.json")["cases"]
    plain = read("fitted.json")["cases"]
    u = read("agreement.json")["cases"]
    old = read(C37 / "meter.json")["cases"]
    allow = guard()
    results = {}
    for c in RECENT:
        r = archive[c]
        allow.clear()
        path = EARLY / (c + "-train.npz")
        allow.add(path)
        for f in (
            LATER / (c + "-match.npz"),
            C37 / "transfer.json",
            Path("paired.json"),
            Path("expanded.json"),
        ):
            try:
                with f.open("rb"):
                    pass
            except PermissionError as e:
                assert str(e) == "blocked input"
            else:
                raise ValueError("unsealed")
        h = dict(np.load(path))
        a = dict(np.load(TRACE / (c + "-conditional.npz")))
        q = dict(np.load(TRACE / (c + "-agreement.npz")))
        p = dict(np.load(TRACE / (c + "-full.npz")))
        assert content(h) == r["original"] and content(a) == mix[c]["hash"]
        assert content(q) == u[c]["hash"] and content(p) == plain[c]["full"]["hash"]
        assert np.array_equal(a["t"], q["t"]) and np.array_equal(p["t"], q["t"])
        controls, meta = local(h["t"], h["y"], q["t"])
        controls["clock"] = q["t"]
        receipt = old[c]["nominal"]
        assert (
            content(controls) == receipt["predictions"] and meta == receipt["metadata"]
        )
        fade = a["hydro"]
        gauge = q["dense"]
        oldpoint = controls["point"]
        current = a["dense_mean"]
        direct = 0.5 * (fade + p["direct"])
        first = 0.5 * (oldpoint + fade)
        pred = {
            "t": q["t"],
            "prior": oldpoint,
            "previous": first,
            "weekly": direct,
            "combined": 0.5 * (direct + current),
            "newmix": current,
            "three": (fade + gauge + oldpoint) / 3.0,
            "hydraulic": fade,
            "gauge": gauge,
            "fallback": np.where(np.isfinite(current), current, fade),
            "formerly": np.where(np.isfinite(first), first, fade),
            "recent": controls["recent"],
        }
        np.savez(TRACE / (c + "-previous.npz"), **pred)
        results[c] = {"hash": content(pred), "old": receipt["predictions"], "denied": 4}
    allow.clear()
    allow.add(Path("previous.json").resolve())
    save("previous", results)


def evaluate():
    archive = read("archive.json")["cases"]
    references = read("previous.json")

    def index(r):
        return (r["case"], r["index"], r["band"])

    prior = {index(r): r for r in read(C36 / "partition.json")["rows"]}
    paired = {index(r): r for r in read("paired.json")["rows"]}
    rows = []
    checked = 0
    for c in RECENT:
        truth = fetch(c, archive[c])
        fields = dict(np.load(TRACE / (c + "-previous.npz")))
        assert content(fields) == references[c]["hash"]
        np.testing.assert_array_equal(truth["t"], fields.pop("t"))
        for b, (a, end) in BANDS.items():
            y = truth["y"][a:end]
            ok = np.isfinite(y)
            for j, m in enumerate(ok.T):
                if m.sum() < 24:
                    continue
                z = y[:, j][m]
                e = {
                    k: v[a:end, j][m] - z
                    for k, v in fields.items()
                    if np.isfinite(v[0, j])
                }
                rms = {
                    k: round(float(np.sqrt(np.mean(v * v))), 6) for k, v in e.items()
                }
                key = c, j, b
                ref = paired[key]
                assert ref["n"] == len(z)
                if key in prior:
                    r = prior[key]
                    assert r["n"] == len(z)
                    assert same(r["rms"]["mix"], rms["formerly"])
                    checked += 1
                if "point" in ref["rms"]:
                    assert same(ref["rms"]["point"], rms["prior"])
                diversity = {}
                if "newmix" in e:
                    for k in ("hydraulic", "gauge", "newmix"):
                        v = e[k]
                        diversity[k] = [
                            round(float(v.mean()), 5),
                            round(float(np.std(v)), 5),
                        ]
                    distance = 0.25 * np.mean((e["hydraulic"] - e["gauge"]) ** 2)
                    diversity["bonus"] = round(float(distance), 5)
                    lhs = np.mean(e["newmix"] ** 2)
                    rhs = (
                        0.5 * (np.mean(e["hydraulic"] ** 2) + np.mean(e["gauge"] ** 2))
                        - distance
                    )
                    assert np.isclose(lhs, rhs, rtol=1.0e-10, atol=1.0e-8)
                rows.append([c, j, b, len(z), rms, diversity])
    assert checked == len(prior)
    print("old mixture and new checks", checked, len(rows))
    compact(
        "mixture",
        {
            "columns": ["case", "index", "band", "n", "rms", "decomposition"],
            "checked": checked,
            "rows": rows,
        },
    )


if __name__ == "__main__":
    {"previous": previous, "evaluate": evaluate}[sys.argv[1]]()
