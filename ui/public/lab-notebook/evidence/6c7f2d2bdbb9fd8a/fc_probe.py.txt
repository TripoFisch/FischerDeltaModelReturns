"""How placement changes the measured concentration during a passage."""

import numpy as np

from fc_fetch import save
from fc_pulse import RAW

# Probe names at the outermost west and at the centerline or closest to
# it, then signed departures from the mean at the section peak and first
# falling half-height. Only first and last group per series.
PROBES = {
    2800: (
        "G",
        "I",
        [(46, -91.7, 34), (54, -4, -4.5)],
        [(78, -56.1, 17.9), (105, 2.7, -5.7)],
    ),
    2900: (
        "H",
        "I",
        [(27, -58.7, 28.7), (32, -4, -2.7)],
        [(45, -42.9, 19.5), (70, 11.5, -4.3)],
    ),
    3000: (
        "F",
        "H",
        [(28, -54.5, 45.2), (32, -0.8, 3.1)],
        [(46, -34.1, 23.7), (65, 5.7, -3.9)],
    ),
    3100: (
        "J",
        "E",
        [(29, -48.5, 26.6), (38, 2.4, -1.3)],
        [(54, -13.4, 6.2), (80, 6.8, -3.4)],
    ),
    3200: (
        "E",
        "J",
        [(29, -84.7, 78.6), (32, -16.5, 3.7)],
        [(50, -66.4, 62.7), (65, 3.3, -3.3)],
    ),
    3400: (
        "F",
        "H",
        [(27, -25.7, 14.6), (40, 11.5, -7.1)],
        [(62, -7.1, 4.5), (80, 8.2, -4.6)],
    ),
}


def check():
    rows = []
    for k, (bank, center, first, final) in PROBES.items():
        for end, pairs in enumerate((first, final)):
            meta, t, y = RAW[k][-1 if end else 0]
            peak = np.argmax(y)
            half = next(i for i in range(peak + 1, len(y)) if y[i] < y[peak] * 0.5)
            for phase, idx, (time, a, b) in zip(
                ("peak", "falling"), (peak, half), pairs, strict=True
            ):
                assert t[idx] == time and min(y[idx] + a, y[idx] + b) >= 0
                rows.append(
                    {
                        "series": k,
                        "group": "last" if end else "first",
                        "distance": meta[0],
                        "phase": phase,
                        "t": time,
                        "bank": bank,
                        "center": center,
                        "bank_over_section": 1 + a / y[idx],
                        "center_over_section": 1 + b / y[idx],
                        "bank_above_center": a > b,
                    }
                )
    save(
        "probes",
        {
            "data": rows,
            "renton_field_contrast_ppb": {
                "1215": {"banks": 40, "center": 110},
                "1300": {"right_bank": 60, "center": 25},
            },
            "by_phase": {
                phase: {
                    k: float(np.median([r[k] for r in rows if r["phase"] == phase]))
                    for k in ("bank_over_section", "center_over_section")
                }
                | {
                    "bank_above_center": sum(
                        r["bank_above_center"] for r in rows if r["phase"] == phase
                    )
                }
                for phase in ("peak", "falling")
            },
        },
    )


if __name__ == "__main__":
    check()
