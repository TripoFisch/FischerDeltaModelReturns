# Does the Franks Tract pressure response depend on assumed opening size or time step?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-franks-admittance-20261230.html) · Bay-Delta water pathways · 2026-12-30 · completed

Stress the local pressure closure by varying how strongly an opening responds and solving the momentum balance more often than the archived reporting clock.

## Question

Do the hydraulic agreement and conservation screens still pass at both widths when opening admittance or the number of internal steps changes?

## Method

Repeat the local hydraulic response without refitting any observations. Treat the archived flows as interval means. Check both unmodified exterior budgets and pressure energy on the substeps.

## Measured

Apply the same flow and storage gates against every eligible date. Compare integrated face flow, sign, altered pressure and gross exchange at the two openings. Require storage aggregation to roundoff. No new sediment score on alternative admittance.

## Results

Both widths passed all 27 hydraulic combinations each. The smallest opening sign agreement is 90.55% at 100 m and 92.51% at 200 m.

The maximum face RMSE between the one-step and four-step nominal responses is 0.113 cubic metres per second or less. Reaggregated channel balances close to within 1e-11 cubic metres.

## Physics

Every opening response and time step kept both face and opening budgets within the registered limits. At twice the reference admittance, the minimum direction agreement of 90.55% barely clears the 90% threshold.

## Prediction

Only simulated hydraulic robustness was tested here. The field comparison is in the companion sediment study.

## Decision

Keep the local response for further experiments. Obtain opening geometry or water-level measurements before treating this parameter as a calibrated field property.

## Limitations

No local pressure records validate the assumed opening admittance. Internal pressure samples are interpolated. The archive has five-minute averages only.

## Reproduction

Use the same water inputs and follow the stress-test instructions. All 54 cases share their parent clock and starting conditions.

## Record history

- 2026-12-30 · After both nominal pressure modes passed the internal water gates, registered a separate robustness test before assessing other opening responses or shorter momentum intervals.
- 2026-12-30 · All 54 checks completed without changing the aperture or choosing a preferred admittance from the results.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-franks-admittance-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-franks-admittance-20261230.json)
