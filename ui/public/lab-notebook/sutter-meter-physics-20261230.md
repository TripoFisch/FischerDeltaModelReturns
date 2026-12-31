# Do the observed level and speed explain the missing Sutter tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/sutter-meter-physics-20261230.html) · Whole-system quality assessment · 2026-12-30 · completed

Recovered water levels show that the profile change costs 1.70% at Steamboat. Sutter has a much larger seasonal flow mismatch than its level error alone suggests.

## Question

Do both controls exaggerate tidal stage, tidal current or the coupling between them at the two forks, and is the original velocity-profile correction still a candidate on recovered pairs?

## Method

Freeze the three exact development clocks, sites and hashes from sutter-meter-coverage-20261230. Use only clean post-issue samples with stage, velocity and discharge all present. Compare against the existing base, shear, earlier Sturgeon and DSM2 time series without tuning. Keep reference offsets out of level errors by removing the mean over each whole start. Split by week. Include original matched support separately. Require at least 1,008 observations plus both weeks to count a date.

Report stage and flow RMS, sign conflict between gauges and simulations with velocity and discharge confirmation, and the ratio and phase of 12.4206 h flow to stage amplitude after jointly fitting a daily cycle, linear drift and mean. No phase correction. A ratio can describe hydraulic response but cannot estimate section area alone. Treat indicators from the same station as dependent. Check if observed and modeled stage differences between the two sloughs carry a coherent lateral pressure gradient after removing unknown datum offsets.

Evaluate frozen method on both sites and both fields with no over 1% station loss and keep prior Turner controls. Record adverse results. Archive no raw records. No new dates or changes to operations.

## Measured

Discharge and demeaned stage RMS, amplitude, timing, direction, spatial differences and station conflicts.

## Results

At Sutter the base relative level error was 8.64 cm against DSM2 at 9.98 cm. Flow error was 37.05 versus 33.25 m³/s on the same 3,934 pairs. Vertical momentum raised those errors to 8.71 cm and 37.11 m³/s.

At Steamboat the base scored 10.44 cm and 22.47 m³/s against DSM2 at 11.27 cm and 29.10 m³/s over 2,664 pairs. Momentum lowered flow error to 21.94 but raised stage error to 10.61 cm. Only 350 November flow pairs were available. The shared stage difference scored 2.53 cm versus 2.48 cm for DSM2 on 3,928 pairs.

At Sutter the base gave 0, 200 and 345 strong directional conflicts in chronological order. Flow per metre of twice-daily level oscillation measured about 170, 102 and 99 m²/s. The base gave 170, 222 and 274 m²/s.

## Physics

Both sloughs receive too large a level oscillation in these replays. The change in Sutter discharge per unit of tidal elevation varies in the opposite direction to observations as the season progresses.

## Prediction

These retrospective records are useful for diagnosing the tide. They do not demonstrate an issued forecast or an independent model victory.

## Decision

Reject the profile change on these measurements as well as the Turner checks. Test the shared forcing and the velocity record separately.

## Limitations

Reference correction, 31 December 2026. Where this study compares the 553-channel Sturgeon replay with older DSM2 channel values, the September 3, October 3 and November 2 starts use different input archives. Sturgeon used nov19-frozen and the older reference used frozen-20261204. The station times match, but those comparisons cannot establish which solver wins on common inputs. Within-Sturgeon changes and direct comparisons to gauges are unaffected.

A later publication cannot establish operational accuracy or validate a rating curve independently. Gauge locations do not coincide with channel midpoints.

## Reproduction

Follow tools/validation/sutter_meter_coverage_20261230/README.md. Check the input digests before interpreting any new publication.

## Record history

- 2026-12-30 · Recorded controls, acceptance criteria and exclusions before inspecting the new test results.
- 2026-12-30 · Replaced the unsupported stage comparison with a separate, explicitly paired replay. Kept all original fork benchmarks intact.
- 2026-12-31 · Audited the input provenance in fork_project.py and qualified the inherited historical DSM2 reference. Original measurements and decisions are preserved.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/sutter-meter-physics-20261230.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/sutter-meter-physics-20261230.json)
