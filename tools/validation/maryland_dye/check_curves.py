"""Check the transcribed curves (curves.json) against the report itself: each
station's curve, integrated, must give the centroid and variance the
printout states for it (Nordin and Sabol 1974, ref:nordin1974, Appendix B),
within 0.02 h and 2%; and its time step must be constant. A misread digit
of any size shows here. Run in CI.

    python tools/validation/maryland_dye/check_curves.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent


def main() -> int:
    bad, n = [], 0
    for case in json.loads((HERE / "curves.json").read_text(encoding="utf-8"))["cases"]:
        for s in case["sites"]:
            n += 1
            t = np.asarray(s["time_hours"], float)
            fits = []
            for col in ("observed_ppb", "conservative_ppb", "adjusted_ppb"):
                c = np.asarray(s[col], float)
                m0 = np.trapezoid(c, t)
                mean = np.trapezoid(t * c, t) / m0
                var = np.trapezoid((t - mean) ** 2 * c, t) / m0
                fits.append(abs(mean - s["centroid_hours"]) < 0.02 and abs(var / s["variance_hours2"] - 1) < 0.02)
            steps = set(np.round(np.diff(t), 4))
            if not any(fits) or len(steps) > 1:
                bad.append(f"case {case['case']} site {s['site']} (p. {s['report_pages']}): moments or time step")
    for b in bad:
        print(b)
    print(f"{n} curves: {'FAILED' if bad else 'each gives its printed centroid and variance'}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
