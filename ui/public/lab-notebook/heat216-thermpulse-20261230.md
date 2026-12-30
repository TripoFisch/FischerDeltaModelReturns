# Does a local temperature anomaly arrive all at once or change with each thermal pulse?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/heat216-thermpulse-20261230.html) · Bay-Delta water temperature · 2026-12-30 · completed

Allowing each new thermal departure to decay from its arrival improves daily changes but weakens the average point estimate.

## Question

Does continuously supplying the shared thermal change improve forecast events after accounting for surface relaxation?

## Method

An exponential damping from launch weakens every forecast adjustment equally at a given lead, even if the atmosphere heated the upstream water only recently. An arriving increment should survive longer than water heated at launch. Also test the possibility that the measured point follows local water during a tide but feels a vertically mixed atmosphere over a longer period.

## Measured

The ten additional mapped CDEC temperature stations on 40 qualifying station-start pairs with 18,031 measurements. The six earlier stations have 39 pairs with 50,345 measurements. Use seven equal-weight starts and score each site first.

## Results

Registered before comparing these estimates.

The continuously driven anomaly scored 0.81687°C at the additional sites, versus 0.78876°C for damping from issue, 0.97931°C in the solver and 0.98318°C for holding. Daily changes scored 0.35273 rather than 0.35979°C with the earlier damping.

Using the full median trajectory as a continuous source scored 0.82549°C. Damping the full median from issue gave 0.79468°C and a smaller second-week error of 0.93201°C versus 0.93581°C in the prior test.

All three point methods beat both baselines in only three of seven starts. At the earlier six, the best of these three means was 0.58157°C versus 0.54180°C for their existing local forecast.

## Physics

Supplying the latest discrepancy after each decay step retains thermal anomalies of recent origin. Locally reconstructed disturbances may instead reflect ordinary transport and sensor differences.

## Prediction

The 24-hour gain and the second-week improvement occur in different trials. No version meets all tests.

## Decision

Reject a switch to continuous thermal increments. Preserve the negative results and the initial atmospheric-damping trial for independent testing.

## Limitations

No independent season, timely water observation receipts, instrument calibration error bounds or timing-matched competitor forecast. Keep every protected period closed.

These are forecasts at measurement points. No temperatures in the underlying simulation change. Sites on one river and dates within a season are not independent. The retrospective archive cannot certify timely receipt.

## Reproduction

Run python -IB tools/validation/heat216_residence_20261230/audit_thermpulse.py from the repository root to recheck the paired evidence. The reconstruction guide lists the earlier archive dependencies and replay commands.

## Record history

- 2026-12-30 · Registered the study before evaluating its new estimates at 2026-12-30T16:53:49.586626+00:00.
- 2026-12-30 · Reject a switch to continuous thermal increments. Preserve the negative results and the initial atmospheric-damping trial for independent testing. Recorded at 2026-12-30T16:56:29.708023+00:00.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/heat216-thermpulse-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/heat216-thermpulse-20261230.json)
