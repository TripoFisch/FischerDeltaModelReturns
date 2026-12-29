# Does the Bay Point mixing rule work when the network has to predict its own vertical density contrast?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/cadence-straining-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

The current timing benefit at Bay Point did not translate to a useful salt improvement when the network supplied its own vertical contrast.

## Question

The measured-gradient diagnostic improved Bay Point current timing. Does this translate into useful salt transport without measured vertical information during verification?

## Method

Use the same six parcel replays with partial passage. Carry the column contrast along the route. Implement the Bay Point lagged friction speed and implicit bottom stress, driving the pressure term from the adjacent lower simulated salinities. Retain neutral, always stratification-limited, stabilizing-only and opposite-sign mixing. Use the average simulated vertical difference across each face and the earlier 5 m depth. Apply the switch to shear exchange only. Keep the existing tracer relaxation so any change is from momentum. Check the cell and sign controls and compare to the sealed transport baseline and the earlier parcel result.

## Measured

Use the existing six-case screen. Require finite nonnegative salt and relative transport residual under 1e-6. At least 24 matched readings per station and window. No loss above 5% in any of seven conductivity windows. Do not reduce wins over holding the last value overall or among excluded gauges. Average and median relative RMSE must not worsen overall or in week two. Check DSM2 QUAL on the three common dates at the seven nominal locations and five better matched ones, full duration and first five days. Do not recommend a physical change at the expense of any full-period win count. No hydraulic changes allowed in a salt-only trial. Follow favorable comparisons with an independent check and stress on starting data. No automatic live activation. Check the neutral contrast and sign reversal in a synthetic split. A better velocity diagnostic on measured inputs cannot substitute for improved gauge performance.

## Results

The stabilizing rule shortened mixing on 41,312 of 2,438,544 face steps, about 1.7%. Limiting whenever stratified affected 42,072. Reversing the sign affected only 733. The circulation tests preserved a uniform tracer, total salt and symmetry under reversal. None of the 24 transport runs needed contrast clipping. Anomaly accounting closed within 1.1e−15 and transport residuals stayed below 4.47e−8.

At Port Chicago the stabilizing rule lowered error from 2,435.65 to 2,434.87 µS/cm relative to its neutral twin. The always-limited alternative gave 2,434.86. The older passing trial had 2,434.03. Most of the change from the original 2,458.06 came from circulation itself.

Across all 233 station periods, the stabilizing rule raised mean relative error by 0.075% against the original control and by 0.103% in week two. At day 14 average error rose from 434.73 to 435.79 µS/cm. The model beat holding the last value on only 96 of 231 full-period comparisons.

All four variants won 15 of 21 DSM2 comparisons at five days and full duration. The 15 stronger location matches stayed at 10 wins overall and fell to 9 in week two. The full matched mean error was 851.12 against DSM2 at 859.41 µS/cm for the stabilizing case.

## Physics

The predicted contrast rarely reaches the mixing limit. It matters whether a test supplies the vertical gradient from nearby instruments or has to generate it from salt transport.

## Prediction

A small gain at Port Chicago misses the regional requirement. Velocity reconstruction with observed drivers and predicted salt skill are distinct tests.

## Decision

Reject this network change. Examine simulated and measured vertical contrast on matched geometry and dates before further changes.

## Limitations

This route uses a fixed 5 m depth, different dates from the Bay Point field study and no direct score of observed shear. These results do not disprove the mechanism at an instrumented point.

Use the existing six own-water development cases from August 19, September 3, October 3, October 18, November 2 at 08 UTC and November 19 at 12 UTC in 2026. Keep each original issue cutoff. The first five trace 336 hours and the last traces 332. For reconstruction, historical external forcing can contain information learned later. Do not touch protected cases. The physical control is the guarded initialization at 77abf861, with the same seven-day warm-up and the same 8 of 43 sites excluded from initialization. No competitor output may enter the solution. Cases are reused and their lead periods overlap. The observed times need not be the original delivery times. Site offset, depth, event-related gaps and instrument drift remain possible.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/cadence-straining-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/cadence-straining-20261229.json)
