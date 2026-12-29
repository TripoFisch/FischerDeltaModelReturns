# Can a short archive tell two nearby tide components apart?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/tide-supply-resolve-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Adjusting the two clocks for weakly resolved frequencies and vertical shear helped short leads. The earlier single astronomical response still won over 14 days.

## Question

Can the winter slowdown and the two August outcomes be reconciled without choosing a clock by month?

## Method

The equal clock blend failed to match the single astronomical response in four well-sampled current issues. Try two independent alternatives. First, keep the estimated local quadratic products but damp the N2 and Q1 amplitudes in both stages with the previous 0.05 times sample-count penalty. Force the penalty to zero for all astronomical regressors. Test this regularized tide alone and at equal weight with astronomy.

Second, improve only the vertical response. Keep the predicted mean but reuse the earlier phase analog shear, and test the two-clock and damped variants with and without the original prelaunch river background. A final adaptive test discounts the fixed seven-frequency prediction by the earlier fraction of energy in its poorly separated N2 and Q1 harmonics. Use a continuous attenuation equal to 1 divided by 1 plus the secondary-to-principal energy ratio, multiplying its one-half share. Estimate energy from the measured prelaunch mean velocity only.

## Measured

Require lower current RMS than the prior local-stress and combined methods at every well-sampled issue and check the same opposing flows and common event timing. Retain lower and upper salt comparisons for the uncorrected clock variants.

## Results

On six eligible profiles, regularizing the two close lines alone averaged 16.61 cm/s and its equal blend with astronomy 12.79. The energy-weighted clock with prior shear and background reached 12.21 versus 11.60 for the prior combination.

The energy-weighted combination improved days 1–5 to 9.35 from 11.68 but worsened week two to 13.44 from 11.31 cm/s. It recorded 54 opposing-flow hits and 74 false calls versus 50 and 59 previously.

January Bay Point improved from 18.46 for the blended clock to 16.44 cm/s but the earlier combined estimate still scored 13.74.

## Physics

Carrying a local vertical response independently of the mean is useful. Reducing the energy of close frequencies was insufficient to correct longer leads.

## Prediction

Early benefits do not persist across issues and horizons.

## Decision

Reject a universal blend. Keep the early forecast advantage as a lead for independent testing.

## Limitations

Damping may remove a real astronomical component. A shared low-frequency change can contaminate both clocks.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject a universal blend. Keep the early forecast advantage as a lead for independent testing.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/tide-supply-resolve-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/tide-supply-resolve-20261229.json)
