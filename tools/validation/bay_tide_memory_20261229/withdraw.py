"""Check archive withdrawal and sampling phase, leaving measured targets untouched."""

import sys
from pathlib import Path

import numpy as np
from catalog import EARLY, LATER, SRC, TRACE, content, read, save
from freeze import guard
from review import compact

from collect import RECENT, WORK
from match import fetch, same
from stationfit import factors

SCENARIOS = ["asStored", "latest", "seven", "p0", "p1", "p2", "p3"]


def scenario(c, r, z, tag):
    t = z["t"]
    ft = r["issue"] + 900 * np.arange(1, r["n"] + 1)
    assert t[-1] == r["issue"]
    y = z["y"].copy()
    if tag == "seven":
        y[:-673] = np.nan
    elif tag.startswith("p"):
        y[(t // 900) % 4 != int(tag[-1])] = np.nan
    out = {
        k: np.full((len(ft), 43), np.nan)
        for k in ("dense", "hourly", "blend", "direct", "hold")
    }
    kept = []
    for j, v in enumerate(y.T):
        p, d = factors(t, v, ft, False)
        if not (d.get("dense") or d.get("hourly")):
            continue
        kept.append([j, d["hours"], d["closing"], d["last"], d["strict"], d["relaxed"]])
        for k in ("hold", "direct"):
            out[k][:, j] = p[k]
        if "fade" in p:
            out["blend"][:, j] = p["fade"]
        for name, use in (("dense", d["strict"]), ("hourly", d["relaxed"])):
            if d[name]:
                out[name][:, j] = p["fade" if use else "direct"]
    out["clock"] = ft
    np.savez(TRACE / (c + "-withdraw-" + tag + ".npz"), **out)
    return {"hash": content(out), "kept": kept}


def construct():
    meta = read("archive.json")["cases"]
    allow = guard()
    receipt = {}
    for c in RECENT:
        allow.clear()
        a, b = WORK / (c + "-train.npz"), EARLY / (c + "-train.npz")
        allow.update([a, b])
        for file in (
            LATER / (c + "-match.npz"),
            EARLY / (c + "-field.npz"),
            Path("expanded.json"),
        ):
            try:
                with file.open("rb"):
                    pass
            except PermissionError as e:
                assert str(e) == "blocked input"
            else:
                raise ValueError("unsealed")
        r = meta[c]
        z, new = dict(np.load(a)), dict(np.load(b))
        assert content(z) == r["train"] and content(new) == r["original"]
        np.testing.assert_array_equal(z["t"][-673:], new["t"])
        diff = np.isfinite(z["y"][-673:]) & ~np.isfinite(new["y"])
        assert diff.sum() == r["overlap"]["borrowed"]
        receipt[c] = {
            "per_station": diff.sum(0).tolist(),
            "asStored": scenario(c, r, z, "asStored"),
        }
        z["y"][-673:] = new["y"]
        for tag in SCENARIOS[1:]:
            receipt[c][tag] = scenario(c, r, z, tag)
    allow.clear()
    allow.add(Path("withdrawal.json").resolve())
    save("withdrawal", receipt)


def evaluate():
    meta = read("archive.json")["cases"]
    seals = read("withdrawal.json")
    controls = {(c, j, b): row for c, j, b, n, row in read("expanded.json")["rows"]}
    saved = []
    check = 0
    for c in RECENT:
        truth = fetch(c, meta[c])
        for tag in SCENARIOS:
            v = dict(np.load(TRACE / (c + "-withdraw-" + tag + ".npz")))
            assert content(v) == seals[c][tag]["hash"]
            np.testing.assert_array_equal(v.pop("clock"), truth["t"])
            for b, stop in [("whole", 1344), ("five", 480)]:
                y = truth["y"][:stop]
                ok = np.isfinite(y)
                n = ok.sum(0)
                for j in range(len(SRC)):
                    if n[j] < 24:
                        continue
                    mask = ok[:, j]
                    error = {
                        k: round(
                            float(
                                np.sqrt(
                                    np.mean((p[:stop, j][mask] - y[:, j][mask]) ** 2)
                                )
                            ),
                            6,
                        )
                        for k, p in v.items()
                        if np.isfinite(p[0, j])
                    }
                    if tag == "asStored":
                        ref = controls[c, j, b]
                        for label in ("dense", "hourly"):
                            assert (label in ref) == (label in error)
                            if label in ref:
                                assert same(error[label], ref[label])
                                check += 1
                    if error:
                        saved.append([c, j, b, int(n[j]), tag, error])
    compact(
        "removed",
        {
            "columns": ["case", "index", "band", "n", "variant", "rms"],
            "checked": check,
            "rows": saved,
        },
    )
    print("archived masks", check, "pairs", len(saved))


if __name__ == "__main__":
    {"construct": construct, "evaluate": evaluate}[sys.argv[1]]()
