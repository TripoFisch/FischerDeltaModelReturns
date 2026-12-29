# Can one gate law cross between the Bay and a physical model without refitting?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/calcasieu-scale-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

Scaling the Alviso loading and drag by gate height overestimated the head needed at Black Bayou.

## Question

Does scaling both head terms by gate height carry the Alviso series-loss improvement over a calibrated constant into a different tidal structure?

## Method

Use the 27 center points in the USGS A3W plot to learn the head scales. Freeze the fit, formulas and design before decoding any performance series. Use only this structural test's historic head and discharge pairs. Fit each of the main two-scale additive energy, unit-amplitude product, and opening-threshold responses by the identical logarithmic grid search. Compare with a constant coefficient fitted on the full A3W set and Sturgeon’s uncalibrated C = 0.65 reference. Do not tune any scale after recovering the laboratory record.

On a free-standing submerged gate, first apply the Alviso fit with each loading or drag scale divided by 4 ft and multiplied by the physical gate height. Use actual reported prototype dimensions and prototype-equivalent outputs, or correctly scaled model inputs when available. Use the actual wetted area for the ideal discharge. The loading estimate omits gate buoyancy. Use all no-insert observations first and the available other buoyancy classes as separate stress tests, never pool them to rescue a result.

The first alternative holds both fitted scales in absolute physical head units, without dimension scaling. The second compares a hinge loading estimated independently from measured submerged weight, the gravitational force times lever arm divided by water specific weight, wetted area and pressure lever arm. Use the report’s lever data if available or compare a separately labeled equal-arm case if only weight and area are provided. Keep the extrapolated drag scale proportional to gate height. No condition-specific empirical calibration.

Where only gate loss is available, compare a transparent limiting diagnostic rather than converting it to observed static head. For reported positive flow, invert the fitted law for required hydraulic head. Subtract one velocity head and report the excess demand and loss coefficient. Compare the sign and scale of disagreement with measured gate-only or system loss, clearly retaining their distinct physical supports.

## Measured

On matched data calculate bias, MAE, RMSE, maximum error and leave-one-out sensitivity, at source units with marker and stated instrumentation uncertainty. Require at least 5% lower whole-panel error than both the trained constant and 0.65 reference on genuinely equivalent hydraulic quantities, no increased error on supported transfer cases, positive head dissipation, passive one-way flow and stability to each deletion. Diagnostic or incomparable losses cannot promote a discharge claim.

## Results

With no buoyancy inserts, head RMSE was 0.3959 ft after height scaling, 0.2083 ft with the original dimensional scales, 0.1923 ft with the calibrated constant and 0.0910 ft at the Sturgeon reference coefficient.

Using the weight inferred from the laboratory plot lowered the error to 0.0358 ft. Using the reported onset of opening lowered it to 0.0195 ft. The first estimate reuses measured discharge.

The transferred height rule also failed with two and four inserts. The three classes were scored separately.

## Physics

Buoyancy and pressure measurement location affect transfer. The fully submerged onset of opening in the no-insert laboratory test was about 0.012 ft.

## Prediction

No supported transfer of the calibrated high-loss Bay law. The calculated error concerns laboratory head at measured discharge.

## Decision

Reject height-only extrapolation. Require a separate velocity-head control before crediting a new loading law.

## Limitations

A laboratory check on rectangular, deliberately buoyant gates cannot establish actual loading or gate schedules at Sunnyvale after 2015.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index distinguishes historical publications, station files and code identities.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject height-only extrapolation. Require a separate velocity-head control before crediting a new loading law.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/calcasieu-scale-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/calcasieu-scale-20261229.json)
