"""Inspect transport errors on matched pulse endpoints and floodplain counts."""

import json
import statistics as st
import sys
from pathlib import Path


def audit(root):
    straight = json.loads((root / "straight.json").read_text())
    waves = json.loads((root / "banks.json").read_text())
    assert len(straight) == 144 and len(waves) == 120
    assert len(
        {(r["shape"], r["minutes"], r["method"], r["direction"]) for r in straight}
    ) == len(straight)
    assert len(
        {(r["shape"], r["minutes"], r["method"], r["mode"]) for r in waves}
    ) == len(waves)
    ref = {
        (r["shape"], r["mode"]): r
        for r in waves
        if r["method"] == "held" and r["minutes"] == 1
    }
    print(
        "minutes method | failed endpoints, wrong direction, moved at rest, max endpoint, mean minute RMS"
    )
    for m in [1, 5, 15]:
        for name in ("published", "averaged", "held", "limited"):
            rows = [r for r in straight if r["method"] == name and r["minutes"] == m]
            assert len(rows) == 12
            if name in ("held", "limited"):
                assert all(
                    r["peak_m"] < 0.1 and not r["n_wrong"] and not r["n_still_moved"]
                    for r in rows
                )
            print(
                m,
                name,
                sum(r["peak_m"] > 0.1 for r in rows),
                sum(r["n_wrong"] for r in rows),
                sum(r["n_still_moved"] for r in rows),
                round(max(r["peak_m"] for r in rows), 4),
                round(st.mean(r["minute_rms_m"] for r in rows), 4),
            )
    print(
        "minutes method | max cell and channel residual, max junction flow error, sum abs gross error, sum abs signed error, maximum error in mass, empty minute counts, empty actual, disagreements, mean absolute occupancy gap by scheme, mean peak gap, mean final gap"
    )
    for m in (1, 5, 15):
        for name in ("published", "averaged", "held", "limited"):
            rows = [r for r in waves if r["method"] == name and r["minutes"] == m]
            err = {"semi-implicit": [], "explicit": []}
            gross = []
            signed = []
            mass = []
            empty = actual = mismatch = 0
            peaks = []
            ends = []
            for r in rows:
                target = ref[r["shape"], r["mode"]]
                for a, key in [(gross, "in_m3"), (signed, "signed_m3")]:
                    a.append(abs(r["water"][key] - target["water"][key]))
                assert len(r["trials"]) == 18
                for x, y in zip(r["trials"], target["trials"], strict=True):
                    assert x["seed"] == y["seed"] and x["lag"] == y["lag"]
                    assert (
                        x["peak"] == max(x["series"])
                        and x["last"] == x["series"][-1]
                        and x["minutes"] == sum(x["series"])
                        and len(x["series"]) == 60 - x["lag"]
                    )
                    if r["shape"] == "closed":
                        assert x["peak"] == 0
                    mass.append(x["mass_error"])
                    empty += x["empty"]
                    actual += x["empty_actual"]
                    mismatch += bool(x["peak"]) != bool(y["peak"])
                    peaks.append(abs(x["peak"] - y["peak"]))
                    ends.append(abs(x["last"] - y["last"]))
                    err[r["mode"]].extend(
                        abs(a - b)
                        for a, b in zip(x["series"], y["series"], strict=True)
                    )
            assert max(mass) < 1.0e-9
            print(
                m,
                name,
                *[
                    round(max(r["water"][v] for r in rows), 7)
                    for v in ["cell_max_m3", "channel_max_m3", "junction_peak_m3s"]
                ],
                round(sum(gross), 3),
                round(sum(signed), 3),
                round(max(mass), 12),
                empty,
                actual,
                mismatch,
                *[round(st.mean(a), 4) for a in (*err.values(), peaks, ends)],
            )


if __name__ == "__main__":
    audit(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent)
