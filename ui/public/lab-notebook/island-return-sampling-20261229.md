# Can old pump samples predict later observations at the same outlet?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/island-return-sampling-20261229.html) · Delta water sources · 2026-12-29 · completed

Later observations test whether the earlier pump range can be used as a hard physical limit. Each year was predicted from earlier years only.

## Question

How often do later observations exceed the range used to limit drain concentrations?

## Method

Use the historical field observations as a rolling annual test of the fixed rules, separate from the Delta replays.

## Measured

Absolute error, root mean square error and range coverage on the same historical samples.

## Results

Upper Jones had 21 tests over 4 outlet-years, of which 0 days fell outside all previous samples. Mean absolute errors in µS/cm were 129.93 using the annual center, 118.17 with seasonal estimates and 138.76 holding the last pre-year reading. The seasonal history was sufficient for 14 tests.

Pescadero at node 169 had 46 tests over 7 outlet-years, of which 4 days fell outside all previous samples. Mean absolute errors in µS/cm were 484.16 using the annual center, 479.89 with seasonal estimates and 484.16 holding the last pre-year reading. The seasonal history was sufficient for 18 tests.

The combined check had 67 tests over 11 outlet-years, of which 4 days fell outside all previous samples. Mean absolute errors in µS/cm were 373.13 using the annual center, 366.51 with seasonal estimates and 375.90 holding the last pre-year reading. The seasonal history was sufficient for 32 tests.

Across all eligible pump days, root mean square errors were 503.99, 492.84 and 495.87 µS/cm in the same order.

Only these two outlets had sufficient repeat coverage for the rolling test. Upper Jones tests spanned 1991–94 and Pescadero tests spanned 1991–97.

## Physics

The full historical range depends on the particular sampled years and pumping conditions. Unobserved tails cannot be ruled out.

## Prediction

This tests historical return-water chemistry at the pumps. Repeated readings are correlated and these field periods predate present operations.

## Decision

Treat the sample range as a diagnostic. Do not replace modern concentrations on that basis.

## Limitations

Monitoring dates are sparse and repeated dates within each site and year are correlated. Historical support cannot establish present concentration.

## Reproduction

Run the accompanying source study scripts from the guide against trusted experimental histories. Verify the compact evidence independently.

## Record history

- 2026-12-29 · Registered before inspecting the new numerical results.
- 2026-12-29 · Checked historical outlet predictions by rolling annual cutoff.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/island-return-sampling-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/island-return-sampling-20261229.json)
