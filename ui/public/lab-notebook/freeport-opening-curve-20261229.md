# Can a river’s rise and fall determine its own extension?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-opening-curve-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Neither self-estimated recession nor a decaying slope improved the final four days.

## Question

A short forecast can end on the rising limb, near the peak or during drainage. Would a causal source curve produce a better extension?

## Method

Estimate the local recession time from the difference between the final two 24-hour forecast means relative to the launch 25-hour mean. If both departures have the same sign and are falling in magnitude, use exponential relaxation with inferred e-folding time bounded to 24–240 hours. Otherwise keep the final forecast. As a separate alternative, use a one-sided trend with a 24-hour exponential decay toward zero slope, and the same sign guard. Keep flow nonnegative. Compare both on the full storm-transfer dates with unchanged launch measurements.

## Measured

Check all eligible releases at 25-hour centered and raw discharge with the same complete targets. Require at least 80% of targets per lead band for comparisons, strict lower average and median paired error on days 11–14 than flat extension and last reading, no first-week degradation, no more than 5% relative loss for any case by week, improvement across seasons and at least eight independent releases before further use. Report mean and signed changes, included and missing station periods. Do not pick ensemble members after verification.

## Results

Thirteen of the 20 issue files could be evaluated. With the falling-flow guard, the two candidates averaged 81.37 and 79.38 m³/s against 78.47 for the frozen endpoint.

Neither improved any of the 13 final-four-day scores. Five and one respectively lost over 5%. For the entire 14 days the corresponding averages were 56.28 and 55.34 against 54.95 m³/s.

## Physics

A two-day change in the issued flow need not follow free drainage. Reservoir decisions and lateral inflow can sustain the final level.

## Prediction

Keeping the original forecast on ambiguous slopes prevented some changes. It provided no positive evidence.

## Decision

Reject both slope rules. Preserve the reference as the operational baseline.

## Limitations

Development comparison during January–November 2026 at Freeport. Use the frozen USGS 11447650 discharge snapshot, UTC measurement timestamps and the historical NOAA CNRFC archives. Launch at 12 UTC the day after each file date, using only files timestamped before launch and readings timestamped no later than launch. The archive timestamp is a proxy for publication. Exact receipt history is unavailable. No protected windows, 2025 or private holdouts. Do not change operations.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-opening-curve-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-opening-curve-20261229.json)
