"""C41. Read only the 13 existing releases, verify content and seal station estimates."""

import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
from catalog import ORIG, SRC, content
from clockfit import ceiling, stand
from freeze import guard

ST = Path(os.environ["ST"])
PRIOR = Path(os.environ["TM"])
C40 = Path(os.environ["C40"])
FORE = ST / "trace"
CALENDAR = ("2022-04-01", "2023-04-01", "2023-09-01")
RECENT = ("aug19", "sep03", "oct03", "oct18", "nov02", "nov19")
DATES = ORIG + CALENDAR + RECENT
BANDS = {
    "five": (0, 480),
    "week2": (672, 1344),
    "d14": (1248, 1344),
    "whole": (0, 1344),
}
LAGS = np.arange(-8, 9)
KEYS = (
    "hold",
    "direct",
    "smooth",
    "echo",
    "all",
    "early",
    "wrong",
    "guard",
    "lag",
    "fixed",
    "invert",
    "last",
    "strict",
)


def load(path):
    return json.loads(Path(path).read_bytes())


def write(file, value):
    Path(file).write_text(
        json.dumps(value, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n"
    )


def checksum(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def verify(name, expected):
    with np.load(name, allow_pickle=False) as z:
        x = dict(z)
    assert content(x) == expected
    return x


def origins():
    # Only clocks and cryptographic identities cross this handoff.
    meta = load(C40 / "archive.json")["cases"]
    direct = load(C40 / "clock.json")
    recent = load(C40 / "conditional.json")["cases"]
    fitted = load(C40 / "fitted.json")["cases"]
    references = {}
    for c in DATES:
        a = meta[c]
        references[c] = {k: a[k] for k in ("issue", "n", "train", "target", "group")}
        references[c].update(clock=direct[c]["hash"], full=fitted[c]["full"]["hash"])
        if c in RECENT:
            references[c]["hydraulic"] = recent[c]["hash"]
        assert a["n"] == (1328 if c == "nov19" else 1344)
    assert set(meta) == set(DATES) and len(SRC) == 43 and SRC[5] == "PCT"
    provenance = {
        k: checksum(C40 / (k + ".json"))
        for k in ("archive", "clock", "conditional", "fitted", "handover", "paired")
    }
    write("inputs.json", {"cases": references, "stations": SRC, "receipts": provenance})


def smooth(x):
    # Average over exactly 97 quarters. Invalid when fewer than 78 survive.
    mask = np.isfinite(x)
    n = np.r_[0, np.cumsum(mask)]
    value = np.r_[0.0, np.cumsum(np.where(mask, x, 0.0))]
    begin = np.clip(np.arange(len(x)) - 48, 0, len(x) - 97)
    count = n[begin + 97] - n[begin]
    return np.where(
        count >= 78, (value[begin + 97] - value[begin]) / np.maximum(1, count), np.nan
    )


def offset(x, choices):
    good = np.isfinite(x)
    if good.sum() < 80:
        return None
    y = x[good]
    fitted = choices[:, good]
    loss = np.mean(
        ((fitted - fitted.mean(1, keepdims=True)) - (y - y.mean())) ** 2, axis=1
    )
    # Smallest shift breaks exact ties.
    return int(min(range(len(LAGS)), key=lambda i: (loss[i], abs(LAGS[i]))) - 8)


def timing(t, v):
    x = v[-672:]
    if np.isfinite(x[:-200]).sum() < 360:
        return [None, None]
    ft = t[-1] + 900 * np.arange(-207, 9)
    wave = stand(t[-672:-200], x[:-200], ft)["productWave"]
    idx = LAGS[:, None] + np.arange(8, 208)
    return [offset(x[-200:][i : i + 100], wave[idx][:, i : i + 100]) for i in (0, 100)]


def prior_wave(v):
    # Earlier 360-hour cycle compared to the 50 hours immediately before issue.
    p = v - smooth(v)
    x, z = p[-200:], p[-1640:-1440]
    ok = np.isfinite(x + z)
    if ok.sum() < 160:
        return 0.0
    denom = float(np.sum(x[ok] ** 2 + z[ok] ** 2))
    return float(np.clip(2 * np.dot(x[ok], z[ok]) / max(1.0, denom), 0, 1))


def scaling(v):
    latest = np.nanmean(v[-672:])
    floor = max(5.0, 0.03 * latest)
    std = max(floor, np.nanstd(v[-672:]))
    blocks = v[-2700:].reshape(-1, 100)
    ok = np.isfinite(blocks).sum(1)
    av = np.where(ok >= 80, np.nansum(blocks, axis=1) / np.maximum(1, ok), np.nan)
    scales = []
    for day in range(1, 15):
        diff = av[day:] - av[:-day]
        q = np.sqrt(np.nanmean(diff**2)) if np.isfinite(diff).sum() >= 4 else 0.0
        scales.append([std, np.hypot(std, q), max(floor, np.sqrt(5.0 * latest))])
    return np.array(scales)


def model(t, v, pred):
    n = len(pred)
    level = smooth(pred)
    assert np.isfinite(level).all()
    wave = pred - level
    y = v - smooth(v)
    lead = np.arange(1, n + 1)
    trust = prior_wave(v)
    out = {}
    for name, h, w in (
        ("echo", 360, 0.5),
        ("all", 360, 1.0),
        ("early", 348, 0.5),
        ("wrong", 366, 0.5),
        ("guard", 360, 0.5 * trust),
    ):
        ids = len(v) - 1 + lead - 4 * h
        assert ids.min() >= 48 and ids.max() + 48 < len(v)
        hist = y[ids]
        out[name] = ceiling(np.where(np.isfinite(hist), pred + w * (hist - wave), pred))
    a, b = timing(t, v)
    damp = np.exp(-lead / 480.0)
    lag = (a + b) / 2.0 if a is not None and b is not None else None
    for name, k in (
        ("lag", lag),
        ("fixed", lag),
        ("invert", None if lag is None else -lag),
        ("last", b),
        ("strict", lag if lag is not None and abs(a - b) <= 2 else None),
    ):
        if k is None or k == 0:
            out[name] = pred.copy()
            continue
        weight = 1 if name == "fixed" else damp
        shifted = np.interp(lead + k, lead, wave)
        out[name] = ceiling(pred + weight * (shifted - wave))
    notes = [a, b, round(trust, 5), int(np.isfinite(y[len(v) - 1 + lead - 1440]).sum())]
    return out, notes


def blocked(c, allow, paths):
    allow.clear()
    allow.update(paths)
    for item in (PRIOR / "proof" / (c + "-match.npz"), C40 / "paired.json"):
        try:
            with item.open("rb"):
                pass
        except PermissionError as exc:
            assert str(exc) == "blocked input"
        else:
            raise AssertionError("unsealed")


def freeze(mode):
    meta = load("inputs.json")["cases"]
    records = {}
    if mode == "mixed":
        clocks = load("sealed.json")
    permitted = guard()
    for c in DATES if mode == "sealed" else RECENT:
        r = meta[c]
        ts = r["issue"] + 900 * np.arange(1, r["n"] + 1)
        support = {}
        if mode == "sealed":
            train = PRIOR / "work" / (c + "-train.npz")
            full = PRIOR / "trace" / (c + "-full.npz")
            ctrl = PRIOR / "trace" / (c + "-clock.npz")
            blocked(c, permitted, [train, full, ctrl])
            v = verify(train, r["train"])
            past = v["t"]
            assert past[-1] == r["issue"] and np.all(np.diff(np.r_[past, ts]) == 900)
            a = verify(full, r["full"])
            b = verify(ctrl, r["clock"])
            assert np.array_equal(ts, a["t"]) and np.array_equal(ts, b["t"])
            shape = b["smooth"].shape
            out = {k: np.full(shape, np.nan) for k in KEYS}
            out["scale"] = np.full((14, len(SRC), 3), np.nan)
            for j, p in enumerate(b["smooth"].T):
                if not np.isfinite(p).all():
                    assert np.isnan(p).all()
                    continue
                pred, notes = model(past, v["y"][:, j], p)
                pred.update(hold=a["hold"][:, j], smooth=p, direct=b["direct"][:, j])
                for k in KEYS:
                    assert np.isfinite(pred[k]).all()
                    out[k][:, j] = pred[k]
                out["scale"][:, j] = scaling(v["y"][:, j])
                support[SRC[j]] = notes
        else:
            hyd = PRIOR / "trace" / (c + "-conditional.npz")
            blocked(c, permitted, [hyd])
            h = verify(hyd, r["hydraulic"])
            x = verify(FORE / (c + "-sealed.npz"), clocks[c]["hash"])
            assert np.array_equal(h["t"], ts) and np.array_equal(ts, x["t"])
            amount = h["hydro"]
            out = {"hydro": amount}
            for name in ("smooth", "echo", "lag"):
                out[name] = 0.5 * (amount + x[name])
            low = np.stack([smooth(row) for row in amount.T], axis=1)
            wave = amount - low
            other = x["smooth"] - np.stack(
                [smooth(row) for row in x["smooth"].T], axis=1
            )
            for key, ratio in (("gauge", 0.0), ("quarter", 0.25), ("model", 1.0)):
                out[key] = np.clip(
                    out["smooth"] + (ratio - 0.5) * (wave - other), 0, 60000
                )
        out["t"] = ts
        records[c] = {"hash": content(out), "denied": 2, "meters": support}
        np.savez(FORE / (c + "-" + mode + ".npz"), **out)
    permitted.add(Path(mode + ".json").resolve())
    write(mode + ".json", records)


if __name__ == "__main__":
    if sys.argv[1] == "inputs":
        origins()
    else:
        assert sys.argv[1] in ("sealed", "mixed")
        freeze(sys.argv[1])
