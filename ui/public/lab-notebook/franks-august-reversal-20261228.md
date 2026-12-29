# Why does the Franks Tract split lose in August?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/franks-august-reversal-20261228.html) · Delta salinity · 2026-12-28 · completed

August began from a much fresher pool. The spatial split pushed predictions lower on every date.

## Question

Is August reversing the direction of exchange, or does the split have the same effect on a background salt error that changed sign?

## Method

Use all six existing windows and the exact observations and cases in franks-salt-partition-plan.md and franks-additional-windows-plan.md. Compare mean target error on the mixed control and mean change under the fixed split by site and week. Decompose the change in mean squared error into the component from the mean and the residual variation. Compare with sector concentration contrast, initial pool concentration, the prior 25-hour Dutch Slough and False River innovations and the separate western-start control. Inspect how the archived water and conductivity runs initialize. No real or protected forward records.

## Measured

Require at least 24 matched times. Attribute reversal primarily to background only if both target sites change in the same direction under the split as on the four development dates, mixed mean bias has opposite sign, and the mean component explains at least half the deterioration. Check the sign after starting from the western readings and report disagreement. Reproduce the decomposition to 1e-8 relative error. Do not use future observed bias to switch arms. Diagnose the next physical test only.

## Results

The August 19 starting pool was 102 µS/cm. During the following fortnight the mixed model averaged 93 too low at Bacon and 116 too low at Holland. The split lowered them by a further 3.8 and 3.9.

The mean contributed +720 and +929 (µS/cm)² to the deterioration, partially offset by improved fluctuations. All other starts had positive mean error at both targets under the original control.

August stayed too fresh with both western starts configured. The prior False River difference was +195 µS/cm. The historical concentration warmup began at zero on August 4 at 08 UTC.

## Physics

The mean accounts for the reversal. Calendar conditions and the length of the initial spin-up are confounded.

## Prediction

Uses the previously simulated trajectories only.

## Decision

Test whether incoming water from before issue should carry the western gauges' corrections into the stored volume.

## Limitations

Frozen 20261204 and nov19-frozen packages. Reuse the archived predictions, pre-issue logs and observation files with hashes. October 18 and August 19 results now known. Calendar time and distance from the archive start are confounded. A single start cannot prove a missing spinup. No DSM2 prediction, calibration or deployment.

Zero initialization is a possibility to isolate separately. Never use future bias to choose a forecast method.

## Reproduction

Follow reproduce.md in tools/validation/bay_franks_20261228. The receipts link the previous inputs, archived outputs and exact solver version.

## Record history

- 2026-12-28 · Registered before examining new results.
- 2026-12-28 · Completed locally on the research server after 2.1.3. Test whether incoming water from before issue should carry the western gauges' corrections into the stored volume.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/franks-august-reversal-20261228.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/franks-august-reversal-20261228.json)
