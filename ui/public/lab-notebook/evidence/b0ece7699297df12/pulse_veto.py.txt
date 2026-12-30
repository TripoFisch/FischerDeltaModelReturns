"""Check salt timing proposals against cycles four through six before launch."""

import numpy as np
from pulse_clock import CORE, CYCLE, infer

NAMES = ("direction", "votes", "projection")


def older(train):
    ix = len(train) + CORE - CYCLE * np.arange(4, 7)[:, None]
    if ix.min() < 0 or ix.max() > len(train) - 1:
        raise ValueError("Need six tidal days")
    data = np.where(np.isfinite(train) & (train >= 0), train, np.nan)
    return np.interp(ix.ravel(), np.arange(len(train)), data).reshape(ix.shape)


def consistent(recent, past):
    a = [recent[k] for k in ("wave", "limb")]
    b = [past[k] for k in ("wave", "limb")]
    return float(bool(any(a) and any(b) and min(a + b) * max(a + b) >= 0))


def votes(samples, control, delta):
    scores = []
    wins = 0
    for obs in samples:
        ok = np.isfinite(obs)
        f = 0.0
        if ok.sum() >= 62:
            resid = obs[ok] - control[ok]
            resid -= resid.mean()
            motion = delta[ok] - delta[ok].mean()
            energy = motion @ motion
            if energy > 1.0e-12:
                scale = float((resid @ motion) / energy)
                wins += int(scale > 0.5)
                f = min(1.0, max(0.0, scale))
        scores.append(f)
    return float(wins >= 2), float(np.median(scores))


def weights(history, raw, control, correction, recent):
    samples = older(history)
    previous = infer(samples, raw)
    agree = consistent(recent, previous)
    vote, weight = votes(samples, control[CORE], correction[CORE])
    return {"direction": agree, "votes": vote, "projection": weight}
