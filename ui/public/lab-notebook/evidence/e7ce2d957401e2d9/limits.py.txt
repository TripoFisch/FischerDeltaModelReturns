"""Fixed-state limit from archived 300-second donor and receiver transactions."""

import json
import sys
from pathlib import Path

import numpy as np
from replay import DATES, digest
from transfer216 import CASES, swap


def envelope(mouth, include_exports):
    """Use mean concentration by donor. Do not feed swapped loads back into storage."""
    values = {mode: 0.0 for mode in CASES}
    exposed = eligible = 0.0
    pairs = possible = skipped = 0
    for row in mouth:
        sources, destinations, load = row[:, :3].T
        if destinations[0] <= 0:
            continue
        exposed += destinations[0]
        total = sources.sum()
        assert not np.any((sources[:4] > 0) & (destinations[:4] > 0))
        q = sources[:4] - destinations[:4]
        if np.sum(q > 0) != 2 or np.sum(q < 0) != 2:
            continue
        pairs += 1
        if not include_exports and destinations[3] > 0 and destinations[4] > 0:
            skipped += 1
            continue
        eligible += destinations[0]
        possible += 1
        c = np.divide(load[:4], sources[:4], out=np.zeros(4), where=sources[:4] > 0)
        for mode in CASES:
            i, k, j, l, z = swap(q, c, total, mode)
            assert j == 0 and l != 0
            values[mode] += float(z * (c[i] - c[k]))
    assert (
        values["clear"]
        <= min(values.values())
        <= max(values.values())
        <= values["muddy"]
    )
    return {
        "volume_to264_m3": exposed,
        "eligible_m3": eligible,
        "pair_count": pairs,
        "skipped": skipped,
        "eligible_count": possible,
        "delta_kg": values,
        "original_kg": float(mouth[:, 0, 3].sum()),
    }


def check(previous):
    old = (
        Path(__file__).resolve().parents[1] / "delta_franks_arms_20261230/node216.json"
    )
    refs = json.loads(old.read_bytes())
    out = {}
    for d in DATES:
        prefix = previous / (d + "-216.npz")
        ref = refs[d]["control"]
        for suffix in ("-7.json", "-7.npz"):
            assert digest(previous / (d + suffix)) == ref[suffix]
        with np.load(prefix) as data:
            assert np.all(np.diff(data["t"]) == 300)
            mouths = data["mouth"]
            assert np.isfinite(mouths).all()
            totals = mouths[:, :, :4].sum(axis=0)
            for i, n in enumerate(("264", "265", "268", "pool", "other")):
                for j, k in enumerate(("in_m3", "out_m3", "in_kg", "out_kg")):
                    np.testing.assert_allclose(
                        totals[i, j], ref["port"][n][k], rtol=1.0e-10, atol=1.0e-8
                    )
            out[d] = {
                "with_external_export": envelope(mouths, True),
                "replay_rule": envelope(mouths, False),
            }
    return out


if __name__ == "__main__":
    result = check(Path(sys.argv[1]))
    (Path(sys.argv[2]) / "limits.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n"
    )
    for day, modes in result.items():
        for name, r in modes.items():
            print(
                day,
                name,
                r["pair_count"],
                r["skipped"],
                r["eligible_m3"] / r["volume_to264_m3"],
                r["delta_kg"],
            )
