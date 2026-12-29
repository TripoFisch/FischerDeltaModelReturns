# Can the bounded profile pass a tougher salt comparison?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/stratification-test-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

The bounded profile improved on the original physics but lost all three Bay Point salt comparisons against carrying the first fortnight’s mean.

## Question

Does the finite-range coupled result survive when the pressure gradient excludes the local gauge or the salt control uses the last fortnight?

## Method

Freeze the previous 12-layer, 60-second linear feedback rule with the instantaneous adjacent range bound. Compare the same rule forced only by the independently recorded Martinez–Mallard 25-hour difference over 30 km. Carry the remote midpoint as the positivity reference. Include one-sample delayed local forcing. For equal pressure scale, test both the raw 30 km range and the 30 km slope times the shorter local chord as separate remote limits. Keep the common mask from the earlier independent check.

On both ranges compare the split control, first-fortnight mean held through the second, and the actual measured zero vertical difference hypothesis. Report velocity and salt error, timing and opposing counts. Preserve partial Toland results and CM31 without a measured vertical difference. Compare centered salt RMS to variation around each observed mean.

## Measured

Require a lower salt error than carrying the first-fortnight mean as well as transfer to the remote pressure pair before claiming that observed vertical chemistry has been captured. No new records or tuning.

## Results

The local profile's vertical conductivity error was 2,321 µS/cm. Delaying the local gradient by one sample gave 2,335. The external Martinez–Mallard gradient gave 2,453 under both tested bounds. The original coupled column gave 2,821.

The first fortnight’s measured mean gave errors of 1,299, 2,625 and 1,430 µS/cm in chronological order, below the profile’s 1,816, 3,054 and 2,093. Remote-profile correlations were between −0.087 and 0.037.

The remote profile still improved Bay Point current error from 5.70 to 5.51 cm/s. This is a conditional current reconstruction on measured timestamps.

## Physics

A lower RMS error than near-zero vertical contrast can come from recovering part of the average salt difference. Timing remains weak.

## Prediction

The tougher comparison fails. The vertical salt cycle remains unresolved despite the current gains.

## Decision

Do not promote. Test spatially transported incoming vertical salt and independent periods in a future experiment.

## Limitations

First-fortnight climatology is measured. It is a benchmark for this conditional reconstruction. The pressure control excludes local sensor values while retaining the timestamps and measured mean current.

A station hindcast cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py for the compact numerical audit, then use the linked replay guide for the complete computation. The input index records public sources and quality constraints. The guide distinguishes the commands that use public evidence alone.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · The original call passed one redundant timestep argument. The corrected call uses the same 60 seconds as planned.
- 2026-12-29 · Do not promote. Test spatially transported incoming vertical salt and independent periods in a future experiment.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/stratification-test-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/stratification-test-20261229.json)
