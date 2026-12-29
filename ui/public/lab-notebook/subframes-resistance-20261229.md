# Can depth-dependent resistance keep the extra current out of the shallowest water?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/subframes-resistance-20261229.html) · Hydraulics between archived forecast times · 2026-12-29 · completed

Making shallow water harder to cross lowered several peak discrepancies. None of the continuous local profiles passed both the average and extreme current checks.

## Question

Would portable wet-channel conductance reduce the hidden-quarter-hour velocity peaks?

## Method

On the original stationary safe graph change only mobility, holding the measured-clock model q series and matched boundary areas fixed. Use edge width times a depth factor divided by centroid distance. Compare still depth, its square, its five-thirds power as a wide-channel friction proxy, and the lower-envelope depth from the known tide plus pressure. Keep the instantaneous forcing targets available. Compare each constant graph and its shared continuous reconstruction on hourly and four-hour clocks.

Use the same direct velocity holdbacks, truth mask, synthetic tide terms and capture of both baseline and tide-aware currents. Keep global, opening, immediately adjacent and six-branch samples. Retain worst-point slope, depth and location for each. Source correction success requires both local flux conservation and bounded velocity errors.

## Measured

Preserve all earlier strict and release budgets. Require less velocity RMS than both linear references in every region, peak and 99th percentile within 0.001 m/s of the better reference, no bank leak and no discontinuous final correction. Compare computation independently. Keep expensive transfer conditional.

## Results

Squaring depth in the mobility reduced the hourly known-tide peak discrepancy from 0.155 to 0.101 m/s for constant transport per triangle. The linear velocity reference gave 0.099 m/s. The allowance was 0.001 m/s.

The five-thirds law delivered 0.00184 m/s RMS with a 0.120 m/s maximum. Both alternatives passed all four-hour velocity checks before smoothing, but still permitted jumps parallel to interior edges.

Across four depth rules, five profile choices and two background inputs, no continuous version passed the combined tests at either clock. The earlier tests of flux and continuity now passed.

## Physics

A depth penalty can reduce local errors. A fitted depth exponent alone cannot establish correct momentum transfer around a shallow channel.

## Prediction

The pressure model is the benchmark in this reconstruction study. No new gauge or independent forecast supports a change.

## Decision

Reject selecting a resistance law solely on the aggregate velocity difference. Keep the full set of checks for global smooth fields.

## Limitations

These depth laws test plausible resistance choices for redistributed flux, not calibrated friction coefficients. The analytical tide inputs are prescribed rather than forecast.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records the archived forcing, solver and survey identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject selecting a resistance law solely on the aggregate velocity difference. Keep the full set of checks for global smooth fields.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/subframes-resistance-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/subframes-resistance-20261229.json)
