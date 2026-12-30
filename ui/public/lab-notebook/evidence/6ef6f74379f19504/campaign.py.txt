"""Common public provenance and private, issue-safe thermal analysis inputs."""

import hashlib
import json
import os
from contextlib import closing
from pathlib import Path

import numpy as np
from liberty import pairs
from memory import ARCHIVE, digest
from pondchannels import BANDS, THERMAL, connect, expanded, get, matched, scores
from run_weather import KEYS, PREVIOUS, archive, cross, read
from thermdecay import survival

ROOT = Path(__file__).resolve().parent
LOCAL = Path(os.environ["U"])
SOURCE = Path(os.environ["REF"])
PRIOR = read(PREVIOUS / "thermdecay.json")
LAYOUT = read(PREVIOUS / "pondchannels.json")["details"]
TARGETS = tuple(k for k, v in LAYOUT.items() if v["eligible"] or v["original"])


def save(path, rec):
    path.write_text(json.dumps(rec, separators=(",", ":"), allow_nan=False) + "\n")


def fingerprint(matrix):
    return hashlib.sha256(
        np.ascontiguousarray(matrix, dtype="<f8").tobytes()
    ).hexdigest()


def reference(d):
    old, *_ = archive(d)
    columns, times, values, proof = expanded(Path(os.environ["BASETHERM"]), d, old)
    assert proof == PRIOR["issues"][d]["certified"]
    access = [columns["names"].index(k) for k in TARGETS]
    for s, i in zip(TARGETS, access, strict=True):
        assert LAYOUT[s]["channel"] == columns["channel_ids"][i]
    return times, values["control"][:, access].astype(float), old


def acquire(d, db):
    times, temperature, old = reference(d)
    case, packet, _, proof = cross.prepare(
        d, Path(os.environ["W"]), Path(os.environ["X"])
    )
    _, water, _, _, grid, flow, sections, clock = case
    _, _, air = cross.inputs(case, packet, "C")
    assert (
        water == old["water"]
        and proof["cycle"] == old["cycle"] < old["issue"] == times[0] - 900
    )
    ids = [grid.channel_ids.index(LAYOUT[s]["channel"]) for s in TARGETS]
    at = np.searchsorted(clock, times)
    np.testing.assert_array_equal(clock[at], times)
    volume = flow.volume[np.ix_(at, ids)].astype(float)
    area = sections.surface[np.ix_(at, ids)].astype(float)
    assert np.min(volume) > 0 and np.min(area) > 0
    depth = volume / area
    derivative = np.stack(
        [
            (air.flux(i, v - 0.1) - air.flux(i, v + 0.1)) / 0.2
            for i, v in zip(at, temperature, strict=True)
        ]
    )
    f = survival(derivative, depth)
    # Check all local derivatives against the earlier independently saved bounds.
    expected = PRIOR["inputs"][d]["ranges"]
    for j, s in enumerate(TARGETS):
        np.testing.assert_allclose(
            f[[0, 95, 671, -1], j], expected[s]["remaining"], rtol=0, atol=1e-12
        )
    issue = old["issue"]
    history = issue + np.arange(-671, 1) * 900
    prior = np.full((len(history), len(TARGETS)), np.nan)
    for j, s in enumerate(TARGETS):
        source, _ = get(db, s, THERMAL, history[0], issue)
        prior[:, j] = [source.get(t, np.nan) for t in history]
    assert history[-1] == issue
    path = LOCAL / "inputs" / (d + ".npz")
    np.savez(
        path,
        temperature=temperature,
        history=history,
        observed=prior,
        times=times,
        depth=depth,
        derivative=derivative,
        remaining=f,
        stations=TARGETS,
    )
    return {
        "issue": issue,
        "cycle": old["cycle"],
        "driver": old["driver_sha256"],
        "water": water,
        "hours": len(times) / 4,
        "thermal": fingerprint(temperature),
        "derivative": fingerprint(derivative),
        "depth": fingerprint(depth),
        "inputs": digest(path),
    }


def generate():
    assert digest(SOURCE) == ARCHIVE
    (LOCAL / "inputs").mkdir(exist_ok=True, parents=True)
    with closing(connect(SOURCE)) as db:
        rec = {d: acquire(d, db) for d in KEYS}
    save(LOCAL / "inputs" / "proof.json", rec)
    return rec


def load(d):
    ref = read(LOCAL / "inputs" / "proof.json")[d]
    p = LOCAL / "inputs" / (d + ".npz")
    assert digest(p) == ref["inputs"]
    with np.load(p) as archive:
        a = {k: archive[k] for k in archive.files}
    assert tuple(a["stations"]) == TARGETS
    assert a["history"][-1] == ref["issue"] and ref["issue"] + 900 == a["times"][0]
    return ref, a


def row(pred, obs, t, issue):
    ix, y, held = obs
    assert "hold" not in pred
    fields = {key: x[ix].astype(float) for key, x in pred.items()}
    fields["hold"] = held
    lead = (t[ix] - issue) / 3600

    def small(test, forecasts):
        if not len(test):
            return None
        a = scores(test, forecasts)
        return [a["n"], *[a["rmse"][k] for k in fields]]

    result = {}
    for b, (lo, hi) in BANDS.items():
        valid = (lead > lo) & (lead <= hi)
        result[b] = small(y[valid], {k: v[valid] for k, v in fields.items()})
    first, last = pairs(t[ix])
    result["changes"] = small(
        y[last] - y[first], {k: v[last] - v[first] for k, v in fields.items()}
    )
    return result


def verify_case(db, d, predictions, times, methods):
    issue = int(times[0] - 900)
    base = PRIOR["issues"][d]["stations"]
    assert set(predictions) <= set(TARGETS)
    out = {}
    for s in TARGETS:
        _, obs = matched(db, s, issue, times)
        assert bool(obs is not None) == ("bands" in base[s])
        if obs is None:
            continue
        assert s in predictions, s
        pred = predictions[s]
        assert list(pred) == list(methods)
        for k, v in pred.items():
            if (
                len(v) != len(times)
                or not np.isfinite(v).all()
                or np.min(v) < -2
                or np.max(v) > 45
            ):
                raise ValueError(f"Invalid forecast for {d} {s} {k}")
        stats = row(pred, obs, times, issue)
        for band, x in stats.items():
            previous = base[s]["bands"][band]
            if not x:
                assert previous is None
                continue
            assert x[0] == previous["n"]
            for j, m in enumerate((*methods, "hold"), 1):
                if m in ("channel", "hold", "damped", "routine"):
                    assert abs(x[j] - previous["rmse"][m]) < 1.0e-5, (
                        s,
                        d,
                        m,
                        band,
                        x[j],
                        previous["rmse"][m],
                    )
        out[s] = stats
    return out


def report(study, methods, compute):
    assert digest(SOURCE) == ARCHIVE
    rec = {"archive": ARCHIVE, "methods": [*methods, "hold"], "issues": {}}
    with closing(connect(SOURCE)) as db:
        for day in KEYS:
            pred, t, proof = compute(day)
            assert proof["issue"] == t[0] - 900
            stamps = verify_case(db, day, pred, t, methods)
            rec["issues"][day] = {"meta": proof, "scores": stamps}
            print(study, day, len(stamps), flush=True)
    save(LOCAL / (study + ".json"), rec)


if __name__ == "__main__":
    generate()
