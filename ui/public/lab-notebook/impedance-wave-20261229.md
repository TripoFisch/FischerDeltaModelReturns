# How much does a moving Bay change the six restored crossings?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/impedance-wave-20261229.html) · Bay and coastal interfaces · 2026-12-29 · completed

A constant-depth response lost many section budgets even in the smaller moving tide.

## Question

Can a fixed-depth crossing response still balance all 31 contacts when the background already carries tide and water depth changes?

## Method

Rebuild the model's real 8,429-node coastal geometry with the six experimental openings in the previous study. Keep the same 31 crossings and 603 quarter-hour flow samples. Use the first 97 time samples, spanning exactly 24 hours, for development. Prescribe a 12.420601 h sinusoidal tide of amplitude 0.25 m at the ocean boundary, starting at crest. Solve with the existing rotating weak-form Sturgeon pressure-wave experiment at mean depth with its original friction and radiation scheme. Apply its predicted varying levels and nodal velocity together. These are controlled probes, not a reconstruction of the actual 2026 tide.

Compare the unmodified potential solver in match_crossings with a constant-depth basis evaluated using the actual mismatch between section volume at the moving level and each native target. Measure the simple version first. Then try dividing the correction multiplied by native mean depth by the actual depth at that vertex, where all nodes remain wet. Preserve original adjustment to every layer. Do not use a basis for a changed wet mask.

Record all exposures below the tracer minimum depth, native solve failures, level extremes, speeds, old and new contact flux, area-weighted normal errors, regional boundary budget, speed error and computational cost. Keep unsupported steps visible. Rebuild direct totals from final rounded velocity on the same geometry. Use a fixed unit-scale pulse at each crossing to verify the original zero-background basis independently.

## Measured

Use the preceding study’s target tolerance of 0.0001 m³/s plus 0.00001 times absolute target. Also check the released solver's absolute 0.01 plus relative 0.000002 criterion. Require RMS vector error below 0.001 m/s, maximum below 0.01 m/s relative to the direct solution on every supported step, no unexplained added boundary flux above 0.01 m³/s, and no greater than 10% peak increase. Do not infer safety in a dry component from fully wet steps.

## Results

The 97 quarter-hour frames covered 24 hours. Total depth stayed above 0.435 m and the background speed reached 1.059 m/s.

Out of 3,007 section-times, a stale response missed 2,999 strict tolerances and 2,691 release tolerances. Its largest error was 45.91 m³/s.

Scaling by the depth ratio still missed 2,816 strict budgets. The direct solve passed all 3,007 when the stored velocity endpoints were widened before integration.

## Physics

Changing the depth changes how discharge is distributed across each opening and the interior pressure response.

## Prediction

The forcing tests numerical behavior. No gauge observations, issued forecasts or competitor results enter this comparison.

## Decision

Reject the unchanged response and depth-only scaling in a moving Bay.

## Limitations

The stage and current modes are internally generated scenarios. Prescribed network flow and tide are intentionally independent to exercise the operator. No field skill comparison is implied.

A physical model test cannot authorize an operational change. No deployment.

## Reproduction

Run quickcheck.py on the published reports. For the complete computation use the replay guide and the exact prior passage inputs.

## Record history

- 2026-12-29 · Registered hypotheses, calendar and acceptance rules before the calculation.
- 2026-12-29 · Reject the unchanged response and depth-only scaling in a moving Bay.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/impedance-wave-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/impedance-wave-20261229.json)
