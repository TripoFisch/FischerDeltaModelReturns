"""Can two compact response models transfer across the 43 gauges?"""

import json
import sys
from pathlib import Path

import numpy as np
from engine import design
from sky import bodies, matrix

from port import CASES, ST, content, inputs, save, sources

ROOT = ST / "envelope"


def predict(t, target, y):
    stamps = np.r_[t, target]
    (m1, m2), (s1, s2), _ = bodies(stamps / 60.0)
    h = (stamps - t[-1]) / 3600.0
    a = matrix([m1 + 0.46 * s1, m2 + 0.46 * s2])
    v = design(h)
    z = v[:, 1:8] + 1j * v[:, 8:]
    b = matrix([z[:, 0], z[:, 2], z[:, 4], z[:, 0] * z[:, 2]])
    ok = np.isfinite(y) & (t > t[-1] - 7 * 86400.0)
    lo, hi = y[ok].min(), y[ok].max()
    arms = {}
    n = len(t)

    def estimate(A, Y):
        coeff, _, rank, _ = np.linalg.lstsq(A[:n][ok], Y[ok], rcond=None)
        assert rank == A.shape[1]
        return A @ coeff

    for tag, A in [("tied", a), ("two", b), ("front", a)]:
        p = np.clip(y, 1.001, 59999.999)
        response = np.log((p - 1) / (60000 - p)) if tag == "front" else y
        fit = estimate(A, response)
        residual = response - fit[:n]
        shift = np.mean(residual[ok & (t > t[-1] - 90000)])
        line = estimate(np.column_stack([np.ones(len(h)), h / 24.0]), residual)
        intercept = line[n - 1]
        slope = line[n + 95] - intercept
        g = (
            np.sign(shift) * min(abs(shift), abs(intercept))
            if shift * intercept > 0
            else 0.0
        )
        for name, delta in [
            ("", 0.0),
            ("_agreed", g),
            ("_slope", g + 7.0 * slope * (1.0 - np.exp(-h[n:] / 168.0))),
        ]:
            raw = fit[n:] + delta
            x = (
                1.0 + 59999.0 / (1.0 + np.exp(-np.clip(raw, -35.0, 35.0)))
                if tag == "front"
                else raw
            )
            arms[tag + name] = np.clip(x, 1.0, 60000.0)
            arms[tag + name + "_range"] = np.clip(x, lo, hi)
    return arms


def read(k):
    return json.loads(Path(k + ".json").read_text())


def generate():
    ROOT.mkdir(exist_ok=True)
    record = {}
    for c, v in read("port-predictions").items():
        assert c in CASES
        t, y, names = inputs(c)
        assert content({"t": t, "y": y}) == v["train"]
        with np.load(ST / "port" / (c + ".npz")) as z:
            assert content(dict(z)) == v["forecast"]
        t1 = t[-1] + 900 * np.arange(1, 1345)
        result = {"time": t1}
        for name in v["eligible"]:
            j = names.index(name)
            for tag, a in predict(t, t1, y[:, j]).items():
                assert np.isfinite(a).all()
                result.setdefault(tag, np.full((1344, 43), np.nan))[:, j] = a
        record[c] = {"train": v["train"], "forecast": content(result)}
        np.savez(ROOT / (c + ".npz"), **result)
    save("envelope-predictions", record)


def score():
    rows = read("portscore")["rows"]
    for c, v in read("envelope-predictions").items():
        _, _, a, b = sources(c)
        with np.load(ROOT / (c + ".npz")) as z:
            fields = dict(z)
        assert content(fields) == v["forecast"]
        with np.load(a) as z:
            t, y, names = z["t"], z["actual"], z["names"].tolist()
        assert np.array_equal(t, fields.pop("time"))
        with np.load(b) as z:
            base = z["y"]
        h = (t - t[0] + 900) / 3600.0
        for r in rows:
            if r["case"] != c:
                continue
            j = r["index"]
            assert names[j] == r["station"]
            mask = {"whole": h <= 336, "five": h <= 120, "week2": h > 168}[r["band"]]
            ok = mask & np.isfinite(y[:, j])
            assert r["n"] == ok.sum()
            target = y[ok, j]
            ref = r["errors"]
            np.testing.assert_allclose(
                ref["base"], np.sqrt(np.mean((base[ok, j] - target) ** 2)), atol=1.0e-7
            )
            out = {
                k: v for k, v in ref.items() if k in ("base", "held", "agreed_range")
            }
            if r["fit"]:
                for tag, x in fields.items():
                    out[tag] = float(np.sqrt(np.mean((x[ok, j] - target) ** 2)))
            elif "held" in ref:
                out.update({tag: ref["held"] for tag in fields})
            r["errors"] = out
    save("envelope", {"rows": rows})


if __name__ == "__main__":
    if len(sys.argv) == 1:
        generate()
    else:
        score()
