"""A forecast-only sensitivity to travel time spread around the original arrival."""

import json
import sys
from pathlib import Path

import events
import numpy as np
from daylight_scores import CONTROLS, KEYS, OLD, SITES, evaluate, load
from waves import smooth

VARIANTS = ("spread", "entire", "daily")


def blur(a, sd_hours):
    if not 0.0 < sd_hours <= 200.0:
        raise ValueError("Unsupported channel exposure hours")
    radius = int(3 * sd_hours * 4)
    kernel = np.exp(-np.sqrt(2.0) * np.abs(np.arange(-radius, radius + 1)) / (4.0 * sd_hours))

    def convolve(x):
        return np.convolve(x, kernel, mode="full")[radius : radius + len(x)]

    return convolve(a) / convolve(np.ones_like(a))


def estimates(lead, y, sd_hours):
    slow = smooth(lead, y)
    ramp = np.minimum(1.0, lead / 90000.0)
    return {
        "spread": y + ramp * (blur(slow, sd_hours) - slow),
        "entire": y + ramp * (blur(y, sd_hours) - y),
        "daily": y + ramp * (blur(slow, 24.0) - slow),
    }


PAIRINGS = {
    "spread": {m: ("residual", m) for m in VARIANTS},
    "combined": {"pair": ("section", "daily"), "unit": ("phase", "daily"), "wide": ("section", "spread")},
}


def run(root, archive, out, study="spread"):
    pairs = PAIRINGS[study]
    variants = tuple(pairs)
    directory = out / study
    directory.mkdir(exist_ok=True)
    prior = load(OLD / "projection.json")
    frozen = load(out / "daylight.json")
    for d in KEYS:
        info = frozen["issues"][d]["meta"]
        meta = {k: info[k] for k in ("water", "issue", "full_h")}
        n = int(info["supported_h"] * 4)
        meta["sd_hours"] = {}
        with np.load(out / "scores" / (d + ".npz")) as f:
            fields = {m: f[m] for m in (*CONTROLS, "times", "sites", "section", "phase")}
        for m in variants:
            fields[m] = fields["residual"].copy()
        lead = fields["times"][:n] - info["issue"]
        assert list(fields["sites"]) == list(SITES)
        for j, s in enumerate(SITES):
            if s not in info["effects"]:
                continue
            sd = info["effects"][s]["channel_hours"]
            meta["sd_hours"][s] = sd
            for source in sorted({p[0] for p in pairs.values()}):
                candidates = estimates(lead, fields[source][:n, j], sd)
                for key, (original, kind) in pairs.items():
                    if original == source:
                        fields[key][:n, j] = candidates[kind]
        np.savez(directory / (d + ".npz"), **fields)
        (directory / (d + ".json")).write_text(json.dumps(meta, allow_nan=False) + "\n")
    evaluate(directory, archive, out, study, prior, CONTROLS, variants, ("average", "coherence", "residual"))
    events.run(
        root,
        archive,
        out,
        study=study,
        name=study + "-events",
        folder=study,
        modes=("fallback", "base", "hold", "residual", *variants),
    )


if __name__ == "__main__":
    for item in PAIRINGS:
        run(*map(Path, sys.argv[1:]), study=item)
