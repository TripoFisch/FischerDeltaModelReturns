# How much does a moving Bay change the six restored crossings?

Can a fixed-depth crossing response still balance all 31 contacts when the background already carries tide and water depth changes?

## Design

Rebuild the model's real 8,429-node coastal geometry with the six experimental openings in the previous study. Keep the same 31 crossings and 603 quarter-hour flow samples. Use the first 97 time samples, spanning exactly 24 hours, for development. Prescribe a 12.420601 h sinusoidal tide of amplitude 0.25 m at the ocean boundary, starting at crest. Solve with the existing rotating weak-form Sturgeon pressure-wave experiment at mean depth with its original friction and radiation scheme. Apply its predicted varying levels and nodal velocity together. These are controlled probes, not a reconstruction of the actual 2026 tide.

Compare the unmodified potential solver in match_crossings with a constant-depth basis evaluated using the actual mismatch between section volume at the moving level and each native target. Measure the simple version first. Then try dividing the correction multiplied by native mean depth by the actual depth at that vertex, where all nodes remain wet. Preserve original adjustment to every layer. Do not use a basis for a changed wet mask.

Record all exposures below the tracer minimum depth, native solve failures, level extremes, speeds, old and new contact flux, area-weighted normal errors, regional boundary budget, speed error and computational cost. Keep unsupported steps visible. Rebuild direct totals from final rounded velocity on the same geometry. Use a fixed unit-scale pulse at each crossing to verify the original zero-background basis independently.

## Evidence and decision

Use the preceding study’s target tolerance of 0.0001 m³/s plus 0.00001 times absolute target. Also check the released solver's absolute 0.01 plus relative 0.000002 criterion. Require RMS vector error below 0.001 m/s, maximum below 0.01 m/s relative to the direct solution on every supported step, no unexplained added boundary flux above 0.01 m³/s, and no greater than 10% peak increase. Do not infer safety in a dry component from fully wet steps.

## Calendar and protection

This independent Sturgeon 2.1.3 experiment uses one CPU and up to 3 GiB on the designated compute guest. Offline only, using the three frozen 2021 survey-based meshes, existing tide equations and previously examined December 2026 model forcing from the passage study. No 2025, C97, protected field dates, new observations, agencies, calibrations, release files or deployments. The input discharges are known. Reserve each separate forcing and geometry for transfer until its declared comparison is fixed.

## Limits

The stage and current modes are internally generated scenarios. Prescribed network flow and tide are intentionally independent to exercise the operator. No field skill comparison is implied.
