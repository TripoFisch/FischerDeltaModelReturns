# Why can the gate and its equation disagree while the water budget closes?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/dutch-zeeland-convergence-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A near-zero head can change the instantaneous sign of solved discharge at the default tolerance. It does not explain the station errors.

## Question

Can solver precision account for the apparent gate trade-off at Roompot, and are the largest discharge mismatches associated with nearly equal levels?

## Method

The prior paired run found a maximum instantaneous difference of about 47 m³/s between Sturgeon's solved discharge and direct reevaluation of the device law. Mass storage and the closed gate checks passed. Before any additional solves, retain the original controls and test the widest discrepancies with current, geometry, area, unit and gaps_mean. Use the continuous ordinary period and Pia with measured exterior support, step 300 seconds. Keep 150 seconds as an existing separate time-step test.

Repeat the native solver with stopping tolerances of 10⁻⁴, 10⁻⁶ and 10⁻⁸ via a local test wrapper only. Retain failure records. Check the exterior-minus-interior head, flow including direction, reevaluated instantaneous native device law, exchange at the adjacent channel, and changes to model stages and closures. Tabulate residuals below an absolute 0.1 mm head and above it. Only use 10-minute exact target pairs.

## Measured

Require agreement within 0.001 m in each gauge's RMSE and equal closure instants at a fixed step. Require unchanged within-window error ordering of candidates at 10⁻⁶ and unchanged candidate pass or fail decisions. Report evidence if slack-flow residuals remain despite smaller errors elsewhere. Do not infer mass loss from a law mismatch or calibrate the stopping tolerance to the field.

## Results

Across the two fully supported cases and five methods, the largest discrepancy between solved and directly reevaluated flow reached 46.79 m³/s. It occurred below 0.0001 mm of head. Above 0.1 mm the worst discrepancy was about 0.21 m³/s.

The maximum discrepancy fell to 0.037 m³/s at tolerance 0.000001 and below 0.000001 m³/s at tolerance 0.00000001. Three default case-steps exceeded the extra sign threshold. Neither tighter test had such a step.

All 30 fixed-step solves kept the closure dates, candidate rankings and station decisions. No station RMS changed by as much as 0.000001 m.

## Physics

An almost level free surface gives a steep local square-root flow response. Rechecking a constitutive equation is distinct from finding a storage leak.

## Prediction

This is a numerical consistency check with negligible impact on the measured-stage scores. Transport effects remain untested.

## Decision

Do not promote a solver tolerance change based on stage. Carry the strict sign check into future transport studies.

## Limitations

Near equal heads the free-surface discharge relation has a large derivative. A small level residual can correspond to an appreciable instantaneous flow difference. Two short replays cannot settle accuracy for every channel.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run check_convergence.py for stored comparisons. Recreate the control and barrier files before running convergence.py for all 30 solves.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Do not promote a solver tolerance change based on stage. Carry the strict sign check into future transport studies.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/dutch-zeeland-convergence-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/dutch-zeeland-convergence-20261229.json)
