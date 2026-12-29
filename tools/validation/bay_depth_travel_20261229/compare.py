"""Evaluate on a common supported mask after the prospective pass."""

import csv
import sys

import numpy as np

from partition import CASES, OLD, REF, H, previous, read, save, sources


def metrics(d, index):
    rms = float(np.sqrt(np.mean(d * d)))
    means = np.bincount(index // 100, weights=d) / np.maximum(
        np.bincount(index // 100), 1.0
    )
    ss = np.mean((d - means[index // 100]) ** 2)
    assert ss <= rms * rms + 1.0e-6
    return rms, float(np.mean(d)), float(np.sqrt(ss))


def score(label):
    old = {
        (r["case"], r["station"], r["band"]): r
        for r in read(OLD / "envelope.json")["rows"]
    }
    with (REF / "levels-stations.csv").open() as f:
        controls = {
            (r["case"], r["station"], r["band"], r["method"]): r
            for r in csv.DictReader(f)
            if r["case"] in CASES
            and r["method"] in ("base", "usual_fading", "usual_steady")
        }
    data = []
    for c in CASES:
        fields = previous(label, c)
        if label != "partition":
            fields = {**previous("partition", c), **fields}
        _, _, f, g = sources(c)
        with np.load(f) as z:
            t, obs, names, hold = z["t"], z["actual"], z["names"].tolist(), z["hold"]
        with np.load(g) as z:
            assert np.array_equal(t, z["t"]) and np.array_equal(z["y"], fields["base"])
        for band, time in {
            "whole": H <= 336,
            "five": H <= 120,
            "week2": H > 168,
            "d14": H > 312,
        }.items():
            for j, name in enumerate(names):
                valid = time & np.isfinite(obs[:, j])
                if valid.sum() < 24:
                    continue
                y = obs[valid, j]
                ids = np.flatnonzero(valid)
                a = controls[c, name, band, "base"]
                assert int(a["n"]) == len(y)
                r = {"case": c, "band": band, "station": name, "index": j, "n": len(y)}
                v = {k: x[valid, j] for k, x in fields.items()}
                if np.isfinite(hold[j]):
                    v["held"] = np.full_like(y, hold[j])
                result = {k: metrics(x - y, ids) for k, x in v.items()}
                rms = {k: values[0] for k, values in result.items()}

                def check(key, q, rms=rms):
                    np.testing.assert_allclose(
                        rms[key], float(q), rtol=1.0e-7, atol=1.0e-4
                    )

                check("base", a["raw"])
                if "held" in rms:
                    check("held", a["held"])
                for tag, variant in [
                    ("fade", "usual_fading"),
                    ("steady", "usual_steady"),
                ]:
                    check(tag, controls[c, name, band, variant]["error"])
                if a["ramp"]:
                    rms["ramp"] = float(a["ramp"])
                if band != "d14":
                    ext = old[c, name, band]
                    assert ext["n"] == len(y)
                    check("base", ext["errors"]["base"])
                    if ext["fit"]:
                        check("tied", ext["errors"]["tied_agreed"])
                    if "qual" in ext:
                        r.update(qual=ext["qual"], strict=ext["strict"])
                if band == "whole":
                    r["bias"] = {k: round(x[1], 5) for k, x in result.items()}
                    r["within"] = {k: round(x[2], 5) for k, x in result.items()}
                    if j == 5:
                        r["scale"] = {
                            k: [
                                round(float(np.sqrt(np.mean((x - a * y) ** 2))), 5)
                                for a in (0.97, 1.03)
                            ]
                            for k, x in v.items()
                        }
                r["rms"] = {k: round(x, 6) for k, x in rms.items()}
                data.append(r)
    save(label, {"rows": data})


if __name__ == "__main__":
    score(sys.argv[1])
