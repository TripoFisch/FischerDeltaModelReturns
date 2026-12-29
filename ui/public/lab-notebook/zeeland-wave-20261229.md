# Can a two-dimensional tide reveal an omitted hydraulic shortcut?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/zeeland-wave-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A two-dimensional pressure calculation recovered the relative timing inside the basin, even when the barrier delayed the whole tide too much.

## Question

Does the measured 2019 basin itself support near-synchronous water levels at Stavenisse and Marollegat when a serial river model predicts a delay over two hours?

## Method

Solve linear free-surface mass and momentum in frequency space over the actual connected water. The lunar semidiurnal component has a period of 12.4206 h. Use a finite-volume mesh with wet fractions and cross-face depth from the 20 m RWS survey. Route each internal current once, with equal and opposite contributions at adjacent cells. The exterior has unit harmonic amplitude scaled only for physical friction to a representative 1.4 m amplitude from Delft Z88. Do not fit against phase or amplitude observations. Keep the original Manning coefficient. Limit to the identified inside survey, with no flux through other limits.

Use two distinct idealizations of the three entrance branches. First prescribe a common interior surface to isolate propagation from entrance losses. Then use the passive hydraulic pressure loss of the 62 spans with the original 0.82 multiplier. For the harmonic gate test linearize the square-root relation via the fundamental of quadratic resistance, preserving the direction of work. Include a constant linearization and a separately converged amplitude-dependent calculation. Report fixed sea head and interior-relative transfer separately. Alternate drag assumptions are declared as sensitivity, never a fit.

Compare Stavenisse and Marollegat independently to the measured current and prior entrance opening at the same development clocks through the previously declared harmonic estimates. Resolve branch timing, phase and complex RMS discrepancies. Check at two spatial resolutions. Register the complete mesh and constants before running. Include no-Coriolis base, rotation only if a conservative discretization can be carried through. State which numerical effects and wetting are omitted.

## Measured

Require closure of complex volume, passive dissipation and mesh stability before using the mechanism for a new representation. Report any failure without estimating actual flood extremes or individual weather effects. A single harmonic can never authorize the reserved field run or an operational selection.

## Results

With the physical spans and the existing multiplier, the 100 m solution gave 72.2 and 83.9 minutes from outside to Stavenisse and Marollegat. The measured lags were 57.8 and 68.4 minutes.

The three-site principal lunar contribution fell from 55.33 cm RMS in the existing graph to 14.99 cm. Prescribing equal levels directly at the passages reduced the inland relative error from 80.62 to 3.10 cm.

The first six pressure solves failed an independent flux check after gate conductances were cast to integers. All six rejected runs remain archived. A floating-point diagonal restored mass and pressure-work checks on the rerun.

## Physics

The linked survey is sufficient to explain much of the interior timing. The short fit and single-frequency equations cannot resolve the full tide.

## Prediction

Single-frequency agreement does not measure storm or issued forecast accuracy.

## Decision

Retain the corrected harmonic diagnostic. Withhold the failed first pressure calculation and test all stages and drying separately.

## Limitations

This frequency-domain calculation resolves a single constituent at fixed mean wetted area. It cannot reproduce storm closure, complete high water, wind response or wetting and drying.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Retain the corrected harmonic diagnostic. Withhold the failed first pressure calculation and test all stages and drying separately.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/zeeland-wave-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/zeeland-wave-20261229.json)
