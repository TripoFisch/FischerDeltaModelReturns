# Can turbulence do enough work to mix a measured salt layer?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/bed-density-work-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Limiting turbulence by the energy needed to lift saltier water helped the flood turn and badly delayed the ebb turn.

## Question

Can the cost of lifting denser water limit mixing without the near-zero velocity instability of a Richardson switch?

## Method

At the two named upper and lower pairs, compare unmodified mixing, measured Richardson mixing, and a finite-energy cap. Fractional reduction of the density jump cannot cost more than the turbulent energy estimated from friction velocity squared. Cost to homogenize two equal layers is g H Δρ / (8ρ). Carry a nonnegative turbulence reservoir forward with production from bed stirring and implicit dissipation, following the earlier energy study. Deplete only the fraction allowed each step. Test a second bound which replenishes the reservoir each step with the original lagged friction speed squared.

Use adjacent unprojected lower gradients with a 25-hour mean and the regional comparator, the same wet-bin and 80% coverage rules, no calibration, fixed 15-minute steps. Retain the measured density jump at every step as an external diagnostic. Include a conservative sensitivity using the signed opposing 5% offsets. Verify the zero-jump limit of the instantaneous reservoir and nonnegative energy. Check all tide turns on common support.

## Measured

Require improved RMS and both tide directions, no loss of matches, across eligible second halves. Treat the saturated and unstratified limits as diagnostics. No scheme enters the release.

## Results

Across three adequately supported CM24 second halves, the ordinary local error was 5.798 cm/s. Carrying a turbulence reservoir raised this to 8.059. Replenishing it each step gave 16.411.

The carried reservoir improved flood timing from 10.23 to 4.60 minutes but worsened ebb timing from 6.47 to 20.34. The common set covered 152 flood and 153 ebb turns. The replenished alternative missed one ebb and produced one extra.

The conservative sensor offset reduced the carried result to 6.422 cm/s. It still lost to ordinary mixing in two of three months.

## Physics

An externally measured density difference repeatedly imposes an energy cost without representing the history of that water. A cap on work can leave too much shear through the opposite reversal.

## Prediction

Both energy alternatives fail the joint test.

## Decision

Reject these externally imposed energy limits. Check the direction and growth of the salt difference.

## Limitations

An external density record is not a prognostic salt budget. Potential energy from temperature and a complete turbulent kinetic energy budget are unavailable.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject these externally imposed energy limits. Check the direction and growth of the salt difference.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/bed-density-work-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/bed-density-work-20261229.json)
