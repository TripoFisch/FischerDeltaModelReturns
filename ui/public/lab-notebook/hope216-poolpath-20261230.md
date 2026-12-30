# Does one continuous pool trajectory remove the abrupt jump at equilibrium?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/hope216-poolpath-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Following the same physical trajectory throughout the interval removed the jump at equilibrium. In the largest previous failure the additional transfer fell from 443.93 cubic metres to the analytical value of 0.02 cubic metres. The calculation remains a reference for isolated, fixed-stage controls.

## Question

Can integrating the same submerged-flow trajectory before and after equalization avoid the large transfer discontinuity while conserving water and correctly handling adjacent intervals?

## Method

Reuse the entire previously disclosed synthetic transfer matrix including all 207 records, all 19 refusal cases and all 18 near-arrival pairs. Keep the existing three uniform pool controls, two directions, equal-level case, native gate-law checks and fixed boundary preconditions. No field, forecast or reserved observations. This is a remedial test on known adverse evidence.

Integrate the continuous time equation over the square root of absolute head for the whole interval, inverting travel time before arrival. Use a numerical quadrature and safeguarded bracket or inversion for both orifices and weirs. Keep signed integrated volume, local head and end flow separate. Preserve a resting state for any duration after arrival. Compare every result against the independent analytical references in the prior matrix. Never use the analytical target to determine a candidate or cutoff.

Test composition by advancing each interval once, in two equal parts and in eight equal parts. Carry the local difference through subsequent parts. Compare the earlier event-only switch and the existing discrete references against the same continuous values. Include the change across 99.9 percent to 100 percent of arrival and the 75, 150 and 300 second controls. Reject an unsupported numerical update.

Retain as an offline reference only if all eligible cases meet 1e-6 cubic metres in transfer and closure, 1e-8 cubic metres per second in end flow and 1e-10 metres in level, including both partitions. Require all negative controls to refuse. Record residuals and all failures. No solver or operational changes.

## Measured

Maximum volume, level, instantaneous flow and time-partition differences, near-arrival change in exchanged volume, unchanged unsupported cases, net budget and registered timing limits.

## Results

The 207 previously disclosed intervals were each evaluated in one, two and eight parts. All met the level, flow, volume and closure limits. The earlier 14 native weir comparisons and all 19 unsupported-input refusals were retained. Sixty-three intervals used fixed durations instead of a fraction of the arrival time.

The discrepancy in volume change across the 18 near-arrival pairs stayed below 8 × 10⁻¹² m³. The orifice control with the earlier 443.93 m³ jump gave 0.0200 m³ for all three partitions, matching the independent analytical solution.

Across the 621 calculations, the largest discrepancy in total water exchange was below 3 × 10⁻¹¹ m³. The largest difference in instantaneous end flow was below 1.5 × 10⁻¹⁴ m³/s. The largest storage imbalance was below 8 × 10⁻¹² m³. These results measure the consistency of the equations and computations.

## Physics

One continuous solution avoids the transition error in isolated reservoirs. It handles an interval with nonzero transfer and zero end flow by preserving both quantities. The assumed local balance requires a known constant exterior level and no other source of momentum or exchange.

## Prediction

No forecast score or comparison to another model.

## Decision

Keep the continuous integration as an offline reference. Any application to more complex systems should first establish which steps are eligible and independently verify signed transport. No production implementation or forecast claim follows from this study.

## Limitations

A single prescribed exterior level over a complete time interval and fixed hydraulic connections are strong assumptions. A measured plateau does not by itself validate them. The test has no field score or deployment implications.

Retesting known failures is an engineering check, not a new independent field validation. Carrying the local difference between substeps is part of the proposed method.

## Reproduction

The method guide lists the three earlier study directories required on PYTHONPATH. From the repository root run python -B tools/validation/hope216_poolpath_20261230/verify216.py in the same project environment.

## Record history

- 2026-12-30 · Registered 2026-12-30T19:27:49.093746+00:00 before evaluating new results.
- 2026-12-30 · Completed 2026-12-30T19:29:47.305619+00:00 after reproducing the source cases and verifying the registered comparisons. No adjustment to the model.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/hope216-poolpath-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/hope216-poolpath-20261230.json)
