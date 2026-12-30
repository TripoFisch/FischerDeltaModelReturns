"""Choose a correction with an earlier week wholly inside the supplied history."""

from pathlib import Path
import json
import sys
import numpy as np

from station_shape import shape
from deliver import baseline
from freeze_shape import OLD, CACHE, BASE, DATES, admit, read, controls, content

METHODS = ("weektest", "halves", "fraction", "outside")


def weights(y, base, new):
    use = np.isfinite(y)
    if use.mean() < 0.8:
        return 0.0, 0.0, 0.0
    change = new - base
    residual = y - base
    gain = residual**2 - (y - new) ** 2
    joint = (
        gain[use].mean() > 0
        and np.abs(residual[use]).mean() > np.abs(y[use] - new[use]).mean()
    )
    consistent = all(
        np.isfinite(x).mean() >= 0.8 and np.nanmean(x) > 0
        for x in np.array_split(gain, 2)
    )
    d = change[use]
    e = np.dot(d, d)
    fraction = np.clip(np.dot(d, residual[use]) / e, 0.0, 1.0) if e > 1.0e-12 else 0.0
    return float(joint), float(consistent), float(fraction)


def width(a):
    return np.diff(np.quantile(a, [0.1, 0.9]))[0]


def outside(history, base):
    widths = []
    for s in history[-300:].reshape(3, 100):
        ok = np.isfinite(s) & (s >= 0)
        if ok.sum() < 75:
            return False
        widths.append(width(s[ok]))
    x = width(base[:100])
    return bool(x < min(widths) or x > max(widths))


def pretest(t, y, n):
    # Split explicitly before supplying any input to the earlier predictor.
    ot, oy = t[:-672], y[:-672]
    issue = ot[-1]
    clock = issue + 900 * np.arange(-2784, 1)
    values = np.full(len(clock), np.nan)
    values[-len(oy) :] = oy
    np.testing.assert_array_equal(clock[-len(ot) :], ot)
    ft = issue + 900 * np.arange(1, n + 1)
    np.testing.assert_array_equal(ft[:672], t[-672:])
    controls_before = baseline(clock, values, ft)
    if controls_before is None:
        return None
    _, lag, echo = controls_before
    before = 0.5 * (lag + echo)
    updated = before.copy()
    last = values[-100:]
    if (np.isfinite(last) & (last >= 0)).sum() >= 75:
        delta = shape(values, before)["continuous"]
        updated = np.maximum(0.0, before + np.exp(-np.arange(1, n + 1) / 480.0) * delta)
    return before[:672], updated[:672]


def prepare(base, dest):
    controls()
    old = json.loads(
        (
            Path(__file__).resolve().parent.parent
            / "salt_station_phase_20261230"
            / "receipts.json"
        ).read_bytes()
    )
    file = dest / "receipts.json"
    jobs = {}
    for case in DATES:
        for cut in ("actual", "week"):
            key = case + "-" + cut
            path = (
                OLD / "work" / (case + "-train.npz")
                if cut == "actual"
                else CACHE / "cards" / (case + "-past.npz")
            )
            jobs[key] = (path, base / (key + ".npz"), dest / (key + ".npz"))
    admit([file, *[p for job in jobs.values() for p in job]])
    hashes = {}
    for key, (src, previous, target) in jobs.items():
        history = read(src, old[key]["history"])
        original = read(previous, old[key]["locked"])
        assert history["t"][-1] == old[key]["launch"] == original["t"][0] - 900
        out = {name: original[name] for name in (*BASE, "t")}
        out.update({k: original["mean"].copy() for k in METHODS})
        applied = np.zeros((43, len(METHODS)))
        supported = 0
        for j, anchor in enumerate(original["mean"].T):
            if not np.isfinite(anchor).all():
                continue
            y = history["y"][:, j]
            check = pretest(history["t"], y, len(anchor))
            if check is not None:
                applied[j, :3] = weights(y[-672:], *check)
                supported += 1
            applied[j, 3] = float(outside(y, anchor))
            for k, fraction in zip(METHODS, applied[j], strict=True):
                adjusted = original["common" if k == "outside" else "moving"][:, j]
                out[k][:, j] = anchor + fraction * (adjusted - anchor)
        np.savez(target, **out)
        hashes[key] = dict(
            **{k: v for k, v in old[key].items() if k != "locked"},
            reference=old[key]["locked"],
            locked=content(out),
            earlier=supported,
            positive=(applied > 0).sum(0).tolist(),
            changed=[
                int(np.any(abs(out[k] - out["mean"]) > 1.0e-8, axis=0).sum())
                for k in METHODS
            ],
        )
    file.write_text(json.dumps(hashes, indent=1) + "\n")
    print("Locked", len(hashes))


if __name__ == "__main__":
    if sys.argv[1] == "forecast":
        prepare(Path(sys.argv[2]), Path(sys.argv[3]))
    elif sys.argv[1] == "grade":
        from score_shape import score

        dest = Path(sys.argv[2])
        score(dest, dest, BASE + METHODS, Path(__file__).with_name("receipts.json"))
    else:
        raise ValueError("expected forecast or grade")
