# Are river thermometers compared at their real positions?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/river-thermometer-position-20261227.html) · River budgets and transport · 2026-12-27 · completed

A 0.60 °C false correction on an exact thermal gradient fell to floating-point roundoff.

## Question

Can a station between cell centres falsely correct a perfectly resolved temperature gradient by comparing to the next downstream sample?

## Method

Use analytic linear river profiles, a nonuniform grid and gauges upstream, downstream and between samples. Compare selecting the next centre with linear interpolation in distance, clamping beyond the sampled reach. Exercise the same observation operator in corrections and validation. Test zero innovation on a perfect profile, positive and negative gradients and known constant offsets. Include cells with only one centre.

## Measured

Require exact gradients and known offsets to floating point tolerance, unchanged on-centre checks, identical fallback without readings and no invalid values. Confirm tests in this and other regions. Do not retune the one-day relaxation time.

## Results

A 0.60 °C false correction on an exact thermal gradient fell to floating-point roundoff.

## Physics

The station now samples between cell centres at its mapped distance. Sensors beyond those centres use the nearest supported value.

## Prediction

Linear profiles demonstrate the observation error. They cannot establish skill during real thermal stratification.

## Decision

Retain the shared interpolation in corrections and diagnostics.

## Limitations

A channel mean may differ from water at one bank or depth. No station coordinates changed.

## Reproduction

Use the attached field report for commands, revision, data requirements and cutoffs. Check the archived summaries offline. Full extraction requires the original files. Use the preserved historical snapshots for exact comparisons.

## Record history

- 2026-12-27 · Registered on December 27 before testing this question.
- 2026-12-27 · Results checked on 27 December UTC. Retain the shared interpolation in corrections and diagnostics.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/river-thermometer-position-20261227.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/river-thermometer-position-20261227.json)
