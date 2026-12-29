"""One-way staging for every Bay Point, Van Sickle and Toland issue."""

import json
import os
import sys
from pathlib import Path

import numpy as np
from bay_forecast_layers_20261229.hybrid import target_guard
from cutoff import save
from engine import ST, N, cases, content, get_train, good
from evaluate import errors, package, velocity

PRIOR = Path(os.environ["PRIOR"])


def read(path):
    return json.loads(Path(path).read_text())


def nvalid(x):
    return int(good(x).sum())


def measures(w):
    q = {
        "velocity": w["flow"],
        "lower": w["bottom"],
        "upper": w["upper"],
        "delta": w["jump"],
        "mid": (w["bottom"] + w["upper"]) * 0.5,
    }
    return {k: x for k, x in q.items() if nvalid(x) > 0}


def validate(w, k, stage):
    stamp = read(PRIOR / "cutoff.json")["cases"][k][stage]
    assert content(w) == stamp["content"]
    launch = int(np.datetime64(k[:7] + "-15", "m").astype(int))
    assert np.array_equal(
        w["t"], launch + 15 * (np.arange(N) - (N if stage == "training" else 0))
    )


def generation(name, run):
    sys.addaudithook(target_guard)
    receipt = {}
    (ST / name).mkdir(exist_ok=True)
    for k in cases():
        w = get_train(k)
        validate(w, k, "training")
        fields, checks = run(w, k)
        traces = {}
        for f, arms in fields.items():
            for tag, value in arms.items():
                assert np.isfinite(value).all() and value.shape == (
                    (N, 2) if f == "velocity" else (N,)
                ), (k, f, tag)
                traces[f + "-" + tag] = value
        np.savez(ST / name / (k + ".npz"), **traces)
        receipt[k] = {
            "train": content(w),
            "predictions": content(traces),
            "checks": checks,
        }
    save(name + "-predictions", receipt)


def predicted(name, k):
    receipt = read(name + "-predictions.json")[k]
    archive = package(ST / name / (k + ".npz"))
    assert content(archive) == receipt["predictions"]
    fields = {}
    for pair, x in archive.items():
        f, tag = pair.split("-")
        fields.setdefault(f, {})[tag] = x
    return fields


def scalars(y, p):
    out = errors(y, p)
    valid = good(y)
    a, b = y[valid], p[valid]
    out.update(
        negative=int(sum(b < 0)),
        observed_negative=int(sum(a < 0)),
        centered=float((a - b).std()),
        observed_std=float(a.std()),
        predicted_std=float(b.std()),
    )
    # Orthogonal projection onto successive 25-hour block means.
    ss = float(((a - b) ** 2).sum())
    d = (y - p).reshape(-1)
    groups = [d[i : i + 100] for i in range(0, N, 100)]
    mu = sum(float(np.nansum(g)) ** 2 / nvalid(g) for g in groups if nvalid(g))
    out["mean25_fraction"] = mu / ss if ss else None
    return out


def score(name, k):
    w = get_train(k)
    validate(w, k, "training")
    v = package(ST / "target" / (k + ".npz"))
    validate(v, k, "target")
    truth = measures(v)
    prior = measures(w)
    fields = predicted(name, k)
    main = fields.get("velocity", {}).get("lunar")
    meta = {
        "strict": all(
            nvalid(a) >= 0.8 * N
            for a in (w["flow"], v["flow"], w["jump"], v["jump"], w["east"], w["west"])
        )
    }
    out = {"context": meta}
    for f, arms in fields.items():
        obs = truth[f]
        q = {
            "n_train": nvalid(prior[f]),
            "n_target": nvalid(obs),
            "daily": good(obs).reshape(14, 96).sum(1).tolist(),
            "scores": {},
        }
        q["adequate"] = min(q["n_train"], q["n_target"]) >= 0.8 * N
        for tag, x in arms.items():
            m = velocity(obs, x, v["t"], main) if f == "velocity" else scalars(obs, x)
            assert m["n"] == q["n_target"]
            q["scores"][tag] = m
        out[f] = q
    return out


def audit(name):
    items = {k: score(name, k) for k in cases()}
    if name == "clocks":
        old = read(PRIOR / "hybrid.json")["cases"]
        for k, item in items.items():
            for f, original, tags in [
                ("velocity", "velocity", ["lunar", "local_stress", "both", "state"]),
                ("delta", "salt", ["lunar", "local_stress", "shift"]),
            ]:
                if f in item:
                    for tag in tags:
                        a = item[f]["scores"][tag]["rms"]
                        b = old[k][original][tag]["rms"]
                        np.testing.assert_allclose(a, b, atol=1.0e-9, rtol=1.0e-10)
    save(name, {"cases": items})


if __name__ == "__main__":
    audit(sys.argv[1])
