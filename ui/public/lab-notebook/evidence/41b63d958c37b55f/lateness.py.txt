"""Stale-clock forecast and persistence controls on the same observed quarters."""

import hashlib
import sys
from pathlib import Path

import numpy as np
from inputs import ARCHIVE, KEYS, SITES, database, load, readings, save
from judge import BANDS, RECORD, judge
from rebuild import WEEK, launch, packet
from score import errors

DELAYS = (0, 1, 2, 4)


def compute(key, archive, out):
    src = out / "matched"
    info, data = packet(key, archive, src)
    t = data["clock"][WEEK:]
    forecasts = {}
    status = {}
    for delay in DELAYS:
        est, able = launch(info, data, delay)
        if delay == 0:
            with np.load(src / (key + ".npz")) as frozen:
                mismatch = float(np.max(abs(est["pair"] - frozen["pair"])))
                assert mismatch < 1e-5
        else:
            # Sentinels must never leak into a forecast from the withheld period.
            perturbed = data["past"].copy()
            perturbed[-delay:, :] = 9999.0
            repeat, ok = launch(info, {**data, "past": perturbed}, delay)
            np.testing.assert_array_equal(able, ok)
            for k in est:
                np.testing.assert_array_equal(est[k], repeat[k])
        _, strict = launch(info, data, delay, retrospective=False)
        assert not strict.any()
        status[str(delay)] = {
            "cutoff": info["issue"] - 900 * delay,
            "usable": able.tolist(),
            "strict_receipts": int(strict.sum()),
        }
        forecasts[delay] = est
    report = {"mismatch": mismatch, "sources": data["receipt"], "availability": status}
    return t, info, forecasts, report


def run(archive, out, dbfile):
    predictions = {k: compute(k, archive, out) for k in KEYS}
    controls = load(out / "attribution.json")
    prior = {(r["start"], r["site"]): r["scores"] for r in controls["rows"]}
    rows = {d: [] for d in DELAYS}
    support = {k: 0 for k in BANDS}
    db = database(dbfile)
    try:
        for key in KEYS:
            t, info, forecasts, _ = predictions[key]
            for j, s in enumerate(SITES):
                catalog = readings(db, s, t[0], t[-1])
                if len(catalog) < 48:
                    continue
                y = np.array([catalog.get(int(i), (np.nan,))[0] for i in t])
                for delay, f in forecasts.items():
                    if not np.isfinite(f["hold"][0, j]):
                        continue
                    old = prior[key, s]
                    scores = {
                        k: errors(values[:, j], y, t, info["issue"], k == "hold")
                        for k, values in f.items()
                    }
                    if not delay:
                        for k, v in scores.items():
                            np.testing.assert_allclose(v, old[k], rtol=0, atol=1e-8)
                        h = (t - info["issue"]) / 3600
                        for name, (lo, hi) in BANDS.items():
                            support[name] += int(
                                np.count_nonzero(np.isfinite(y) & (h > lo) & (h <= hi))
                            )
                        scores.update({k: old[k] for k in ("base", "L", "residual")})
                    seal = hashlib.sha256()
                    for name in sorted(f):
                        seal.update(f[name][:, j].astype("<f8").tobytes())
                    rows[delay].append(
                        {
                            "start": key,
                            "site": s,
                            "scores": scores,
                            "predictions_sha256": seal.hexdigest(),
                        }
                    )
    finally:
        db.close()
    late = {}
    for delay in DELAYS:
        table = rows[delay]
        # Do not let dropping a station improve an aggregate.
        assert [(r["start"], r["site"]) for r in table] == list(prior)
        results = judge(table)
        print(
            delay,
            results["checks"]["plain"]["passed"],
            results["checks"]["plain"]["criteria"],
        )
        for name in ("hold", "pair", "plain"):
            print(name, [round(results["mean"][name][k], 6) for k in BANDS])
        late[str(delay)] = {"rows": table, "results": results}
    print(support)
    print("largest difference", max(c[3]["mismatch"] for c in predictions.values()))
    save(
        out / "lateness.json",
        dict(
            archive_sha256=ARCHIVE,
            fields=RECORD,
            inputs={k: p[1] for k, p in predictions.items()},
            **late["0"],
        ),
    )
    save(
        out / "delay.json",
        {
            "receipts": {k: p[3] for k, p in predictions.items()},
            "fields": RECORD,
            "leads": support,
            "delays": late,
        },
    )


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
