"""Join archived targets only after all predictions are generated and hashed."""

import json
import sys
from pathlib import Path

import numpy as np

from cutoff import save
from engine import ST, N, cases, content, get_train, good


def read(k):
    return json.loads(Path(k + ".json").read_text())


def package(path):
    with np.load(path) as f:
        return {k: f[k] for k in f.files}


def observed(k):
    return package(ST / "target" / (k + ".npz"))


def rms(x):
    return float(np.sqrt(np.mean(x * x)))


def errors(actual, trial):
    keep = good(actual)
    assert len(keep) == N

    def part(i, j):
        q = keep & (np.arange(N) >= i * 96) & (np.arange(N) < j * 96)
        if not q.any():
            return None
        return rms(actual[q] - trial[q])

    return {
        "n": int(keep.sum()),
        "rms": part(0, 14),
        "first5": part(0, 5),
        "week2": part(7, 14),
        "daily": [part(i, i + 1) for i in range(14)],
        "bias": float(np.mean(trial[keep] - actual[keep])),
    }


def events(clock, actual, predictor, base):
    from alternatives import crossing, match

    valid = good(actual)

    # Forecast is complete. Score common visible rows. Stable directions
    # and independent 90-minute matches follow the bed-observed definition.
    def directions(q):
        return [crossing(clock, np.where(valid, x, np.nan)) for x in q.T]

    a, b, c = map(directions, [actual, predictor, base])
    data = {}
    for direction in ["flood", "ebb"]:
        obs = pred = hits = 0
        vals = []
        for col in range(2):
            r = a[col][direction]
            x = b[col][direction]
            baseline = c[col][direction]
            obs += len(r)
            pred += len(x)

            def complete(times):
                return valid[
                    max(0, np.searchsorted(clock, min(times)) - 1) : np.searchsorted(
                        clock, max(times)
                    )
                    + 1
                ].all()

            hits += sum(complete(y) for y in match(clock, r, [x]))
            vals.extend(row for row in match(clock, r, [x, baseline]) if complete(row))
        info = {
            "observed": obs,
            "predicted": pred,
            "individually_matched": int(hits),
            "common": len(vals),
        }
        if vals:
            t, x, y = np.array(vals).T
            info.update(mae=float(abs(t - x).mean()), lunar=float(abs(t - y).mean()))
        data[direction] = info
    return data


def velocity(actual, x, clock, base):
    result = errors(actual, x)
    keep = good(actual)
    obs = actual[keep]
    sim = x[keep]
    result["mean_rms"] = rms((obs - sim).mean(1))
    result["shear_rms"] = rms(0.5 * ((obs[:, 0] - obs[:, 1]) - (sim[:, 0] - sim[:, 1])))
    assert abs(
        result["rms"] ** 2 - result["mean_rms"] ** 2 - result["shear_rms"] ** 2
    ) < 1e-7 * max(1.0, result["rms"] ** 2)

    def opp(v):
        return (v.min(1) <= -0.02) & (v.max(1) >= 0.02)

    mask = opp(obs)
    predicted = opp(sim)
    hit = int(sum(mask & predicted & (obs[:, 0] * sim[:, 0] > 0)))
    result.update(opposed=int(sum(mask)), hits=hit, false=int(sum(predicted)) - hit)
    result.update(events(clock, actual, x, base))
    return result


def assess(data, actual, train):
    strong = lambda field: all(
        good(row[field]).mean() >= 0.8 for row in (actual, train)
    )
    status = {
        "velocity": strong("flow"),
        "salt": strong("jump"),
        "pair": bool(min(good(train[k]).mean() for k in ("west", "east")) >= 0.8),
    }
    results = {"adequate": status, "velocity": {}, "salt": {}}
    for tag, x in data.items():
        if tag.startswith("v_"):
            results["velocity"][tag[2:]] = velocity(
                actual["flow"], x, actual["t"], data["v_lunar"]
            )
        else:
            out = errors(actual["jump"], x)
            ok = good(actual["jump"])
            a, b = actual["jump"][ok], x[ok]
            out.update(
                centered_rms=float((a - b).std()),
                observed_std=float(a.std()),
                correlation=float(np.corrcoef(a, b)[0, 1])
                if min(a.std(), b.std()) > 1.0e-9
                else None,
                below_zero=int(sum(b < 0)),
            )
            results["salt"][tag[2:]] = out
    return results


def run(name):
    summary = {}
    logs = read(name + "-predictions")
    for k in cases():
        data = package(ST / name / (k + ".npz"))
        assert content(data) == logs[k]["prediction"]
        train = get_train(k)
        assert content(train) == logs[k]["train"]
        actual = observed(k)
        assert content(actual) == read("cutoff")["cases"][k]["target"]["content"]
        assert actual["t"][0] == train["t"][-1] + 15
        summary[k] = assess(data, actual, train)
    save(name, {"cases": summary})


if __name__ == "__main__":
    run(sys.argv[1])
