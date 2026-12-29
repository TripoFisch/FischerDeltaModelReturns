"""Only prelaunch windows and a computed 14-day clock enter these models."""

import hashlib
import json
from pathlib import Path

import numpy as np

from cutoff import ST, N

M2 = 12.420601
RATES = np.r_[
    2 * np.pi / np.array([M2, 12.0, 23.93447, 25.81934, M2 / 2]),
    np.array([28.439730, 13.398661]) * np.pi / 180,
]
INDEX = np.arange(N)
TRAIN = INDEX * 0.25
FUTURE = TRAIN + N * 0.25
ALL = np.r_[TRAIN, FUTURE]


def get_train(k):
    with np.load(ST / "training" / (k + ".npz")) as data:
        return {key: z.item() if z.ndim == 0 else z for key, z in data.items()}


def content(data):
    h = hashlib.sha256()
    for key in sorted(data):
        h.update(key.encode())
        h.update(np.ascontiguousarray(data[key]).tobytes())
    return h.hexdigest()


def cases():
    # The observed masks are never used when selecting or fitting a predictor.
    return [p.stem for p in sorted((ST / "training").glob("*.npz"))]


def good(x):
    return np.all(np.isfinite(x.reshape(len(x), -1)), axis=1)


def design(at, rates=RATES):
    phase = at[:, None] * rates
    return np.column_stack([np.ones(len(at)), np.cos(phase), np.sin(phase)])


def fit(y, at=FUTURE, rates=RATES):
    assert len(y) == N
    keep = good(y)
    x = design(TRAIN[keep], rates)
    coeff, _, rank, _ = np.linalg.lstsq(x, y[keep], rcond=None)
    assert rank == len(coeff) and keep.sum() >= 96
    return design(at, rates) @ coeff


def layers(u, d):
    return np.stack([u + d, u - d], axis=1)


def last(x):
    q = x[good(x)][-1]
    return np.broadcast_to(q, x.shape).copy()


def average(x):
    return np.broadcast_to(x[good(x)].mean(axis=0), x.shape).copy()


def backfill(x):
    return np.where(np.isfinite(x), x, fit(x, TRAIN))


def memory(flow, future):
    # Five-term one-hour memory model in bay_bed_observed_20261229/lunar.py.
    u = flow.mean(1)
    d = 0.5 * (flow[:, 0] - flow[:, 1])

    def features(x):
        past = np.lib.stride_tricks.sliding_window_view(x, 5)
        q = past[:, -1]
        wt = np.exp(-np.arange(4, -1, -1) / 2.0)
        history = np.tanh((past @ (wt / wt.sum())) / 0.35)
        acceleration = (q - past[:, -2]) / 15.0
        return np.column_stack(
            [np.ones(len(q)), q, acceleration, history, acceleration * abs(history)]
        )

    X = features(u)
    use = good(X)
    b = np.linalg.lstsq(X[use], d[4:][use], rcond=None)[0]
    seed = np.where(np.isfinite(u[-4:]), u[-4:], future[0])
    return features(np.r_[seed, future]) @ b


def physical(w, k, mean, west, east, n=12):
    from profile import weights

    from supply import stack

    assert len(mean) == len(west) == len(east) == N * 2
    H = w["H"]
    L = w["L"]
    g = (west - east) / L
    mid = 0.5 * (west + east)
    v, c, audit = stack(mean, g, mid, H, n, 1, L, abs(west - east))
    z = w["first"] + 0.3 * np.arange(w["bins"])
    assert z[-1] < H
    a = np.clip(len(z) / 2.0 - np.arange(len(z)), 0.0, 1.0) * 2 / len(z)
    d = (v @ weights(z, H, n).T) @ (0.5 * (a - a[::-1]))
    if k.endswith("CM24"):
        diff = c @ (weights(4 * 0.3048, H, n) - weights(30 * 0.3048, H, n))
    else:
        diff = c[:, : n // 2].mean(1) - c[:, n // 2 :].mean(1)
    assert np.nanmin(diff) > -1.0e-7
    return layers(mean, d), diff, audit


def forecast(w, k):
    x = w["flow"]
    u = x.mean(1)
    tidal = fit(x)
    future = tidal.mean(1)
    full = np.r_[backfill(u), future]
    speed = {
        "hold": last(x),
        "mean": average(x),
        "lunar": tidal,
        "memory": layers(future, memory(x, future)),
    }
    salt = {}
    if good(w["jump"]).sum() >= 96:
        y = w["jump"]
        salt.update(hold=last(y), mean=average(y), lunar=fit(y), zero=np.zeros(N))
    logs = {}
    if min(good(w[q]).sum() for q in ("west", "east")) >= 96:
        for tag, fn in [("column", fit), ("steady", average)]:
            a, b = [
                np.clip(np.r_[backfill(w[q]), fn(w[q])], 1.0, 60000.0)
                for q in ("west", "east")
            ]
            v, j, info = physical(w, k, full, a, b)
            logs[tag] = info
            speed[tag] = v[N:]
            if salt:
                salt[tag] = j[N:]
    return speed, salt, logs


def split_methods(v, s):
    return {
        **{"v_" + k: x for k, x in v.items()},
        **{"s_" + k: x for k, x in s.items()},
    }


def emit(name, methods):
    folder = ST / name
    folder.mkdir(exist_ok=True)
    logs = {}
    for k in cases():
        train = get_train(k)
        assert train["t"][-1] + 15 == int(np.datetime64(k[:7] + "-15", "m").astype(int))
        assert all(len(x) == N for x in train.values() if isinstance(x, np.ndarray))
        speed, salt, log = methods(train, k)
        package = split_methods(speed, salt)
        for f, x in package.items():
            assert np.isfinite(x).all() and x.shape == (
                (N, 2) if f.startswith("v_") else (N,)
            ), (k, f)
        np.savez(folder / (k + ".npz"), **package)
        logs[k] = {"train": content(train), "prediction": content(package), "log": log}
    Path(name + "-predictions.json").write_text(
        json.dumps(logs, indent=2, allow_nan=False) + "\n"
    )


if __name__ == "__main__":
    emit("baseline", forecast)
