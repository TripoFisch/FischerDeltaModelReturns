# Why did the salt estimates miss?

The input is the frozen six-date replay from salt_phase_trust_20261230.
This study only reads completed predictions and the original evaluation
records. It never changes a forecast or drops observations on suspicion.

Follow the salt transfer guide in the sibling studies. Use Python with
NumPy, pytest, Shapely 2 and pyproj. Keep the same module search paths
and private control index as the phase study. Add the sibling
heat216_optics_20261230 directory to PYTHONPATH for chainage.py.
Run from this directory with PHASE pointing to the six frozen predictions,
CHECK an empty output directory and EXTRACT the original geometry zip.

    python -m pytest -q test_diagnostics.py
    python diagnose.py "$PHASE" "$CHECK" > "$CHECK/results.txt"
    python support.py "$EXTRACT" > "$CHECK/support.csv"
    for f in budget.csv summary.json versus.csv results.txt support.csv
    do
      cmp "$CHECK/$f" "$f"
    done

Forecast and target arrays are separately checked against their original
locks. The evaluator also reproduces the sample counts and method scores.
Methods include holding, raw hydraulics, a level adjustment, a station
history estimate and two equal combinations. The continuous combination
adjusts pulse shape using prior agreement on timing before combining.

The five-day period covers 480 quarter hours. The complete period covers
336 hours except the last start with 332. Each eligible start has at least
80% data. The error is modeled minus measured conductivity in µS/cm.
The columns in results.txt are horizon, method, group, count, mean of
individual root mean square errors, fraction of total squared error in
25-hour means, median of the individual fractions, potential reduction
in centered squared error by shifting each complete block in hindsight,
isolated reading count, then average errors omitting flagged samples,
the single worst observation, or the most consequential block per start.
Read timing only on the common interior. It cannot be subtracted from
the full-period error. See screen.md for the isolated-return rule.

budget.csv contains the per-start details. summary.json adds group results.
versus.csv keeps the prior QUAL comparisons, with negative differences in
Sturgeon's favor. The core flag excludes Port Chicago and Prisoners Point
from the stricter comparison because of their known location questions.

support.csv matches exact station codes, preferring the frozen Montezuma
CDEC metadata to regional map entries. It uses the aligned-locations.csv
samples of bay_reaches_20261229 and the pinned Turner geometry. Coordinates
transform from longitude and latitude to EPSG 32610. The sample gap is
straight-line distance, channel gap is perpendicular or endpoint distance,
and the signed hydraulic offset scales the projected change in fraction
by the modeled channel length, positive downstream. No nearest-line
substitution is made. A bank instrument can be far from the axis. Map
entries are descriptive, not survey evidence of current deployment.
