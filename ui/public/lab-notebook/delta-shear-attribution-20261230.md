# Why does Sutter lose while its neighbors gain?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-shear-attribution-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Twice-daily errors account for more than half of Sutter's squared error at each start. Steamboat tracks reversals much more closely.

## Question

Are the station differences due to initial or slow flow, tidal amplitude, timing, or a mismatch in the original forcing used by these archives?

## Method

Use only the verified inputs and exact quarters from delta-shear-transfer-20261230. Reproduce the earlier Sutter discharge checkpoints and compare the two saved Sturgeon controls and the component discharge entering through Freeport. Inspect provenance of controls before interpreting the DSM2 comparison. Make no attribution from total score alone.

On common pairs for each of the three starts, separate squared error into mean, time trend, paired diurnal, paired semidiurnal and remaining components using an orthogonal least-squares decomposition. Fit only for diagnostics. Compare the start-to-start tidal amplitude and direction at every station. Compare simulated and measured Sutter to Steamboat variability, including slack and counts of exact repeated steps. Missing or flat readings alone cannot justify editing gauges.

For all full-support sites count directional losses above a common absolute 5 cubic metre per second magnitude on observations, original and shear. Test ±5% multiplicative observation stress and omitting one start at a time, no time shifting or post hoc selection of sites. Report both weeks even if thin. Stop at diagnosis.

## Measured

Error shares, paired tide standard deviations, observed and modeled sign change counts, net supply, changed control differences, omission losses and opposing directions.

## Results

The twice-daily components account for 53.4%, 63.6% and 57.4% at Sutter in time order. The observations never crossed directly between signs on consecutive quarters. The control did so 0, 30 and 51 times. Neither model fixed the 562 directional conflicts among 3,856 strong comparisons.

At Steamboat, observations crossed 32 and 50 times on the two supported dates against 34 and 52 in the control. No repeated Sutter reading ran longer than two consecutive quarters.

Sutter's loss persisted under ±5% scale stress and omitting each issue. Georgiana's small gain turned into a 0.02% loss without November. The two control archives differ at Freeport by 6.56, 10.63 and 12.12 m³/s RMS.

## Physics

The harmonic breakdown locates the error in time. Different boundary conditions, a filtered field series and an incorrect tidal response can each contribute.

## Prediction

These historical replays contain hindsight. They cannot establish operational skill or a new competitive forecast result.

## Decision

Audit the field records and sign conventions before changing the channels. Retain the readings and all losses.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected.

The original archives were generated for different research questions. Energy at one frequency is not causal attribution. Measurement stresses are hypothetical, not estimated confidence intervals.

## Reproduction

Use the repeat commands in tools/validation/delta_shear_transfer_20261230/README.md. Only the original development dates are needed.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Verified energy conservation, crossings across gaps and reproducibility on the same three starts.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-shear-attribution-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-shear-attribution-20261230.json)
