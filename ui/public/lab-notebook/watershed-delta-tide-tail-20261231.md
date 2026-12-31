# Does the last quarter-hour of the Delta tide disappear at the forecast edge?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-tide-tail-20261231.html) · Astronomical horizon and actual forecast clock · 2026-12-31 · completed

A known neighboring astronomical tick changed seventeen final levels. Pooled final error fell from 9.085 to 8.915 cm but only six endpoints improved, and the average absolute miss rose.

## Question

When the fitted lag is negative, can the solver carry its own tide all the way to the final time without holding the previous value?

## Method

Run the actual unmodified carried_on path with a read-only synthetic station source and the same historical CDEC and NOAA records used in the three earlier Martinez tide studies. Compare the entire production-style forecast against a recreation using the measured cutoff and exact seven-day fit. Never replace the earlier sealed controls. Use all supported 2022, 2023, 2024 issues and the existing 2026 starts. Keep the shortened November 19 challenge separate.

Keep the original fitted lag, gain, blend and floor. First, carry one more known astronomy sample through the interpolation using only the existing half-open store request. Second, admit up to eight previously published astronomical ticks when actually supplied. Third, when any required extra tick is absent or invalid, preserve the exact production forecast. The fully padded arm diagnoses an upper bound when its issue-time delivery cannot be established. Never extrapolate a new weather or water observation.

Compare raw quarter-hour measurements on the full window, last day, final two hours and last instant. Separate changed and unchanged issues. Check all common old values before the missing tail for identity. Test synthetic short and long shifts of both signs, data gaps, unsupported added samples and no new calls for the one-sample case. Inspect available private station snapshots to distinguish an actual delivery gap from a truncated monitoring export.

A scoped candidate needs exact agreement on unaffected values, no new provider request for the primary method, exact fallback with absent or invalid support, at least twelve changed supported full starts across the retrospective panels, improved final RMS and no annual deterioration above one percent in the last day or complete window. Treat reconstructed forecast coverage as an implementation test. No live change without evidence at the actual boundary clock.

## Measured

Supported astronomical tail ticks, previous held samples, exact control agreement, last-step and full-period RMS in centimeters.

## Results

Seventeen of 55 supported final instants changed. Pooled final RMS fell from 9.085 to 8.915 cm, while mean absolute error rose from 6.926 to 6.975 cm. Only six of the changed endpoints improved.

Each affected shift needed one extra tick. The longer-support alternative gave the same result. Seventy synthetic fallback checks and every unchanged prefix matched. The primary arm used the exact existing query count.

Annual 14-day average RMS moved by less than 0.001 cm. Final error improved in 2022 and 2023 but increased in 2024 and 2026.

The available monitor copy ended near its capture time. It cannot establish which astronomical samples would reach a real forecast out to day 14. The 332-hour November challenge remains separate.

## Physics

A shifted astronomical wave sometimes requires the next known value for linear interpolation. Dropping that neighbor truncates the tide and leaves a held level. This is software support for a known signal, independent of measuring a future water level.

## Prediction

The final level should change only when the signed lag reads past the last grid point. One extra supported astronomical tick should be enough for all delays shorter than 15 minutes. Extra support should leave all earlier predictions untouched.

## Decision

Hold an across-the-board change. The main historical RMS criterion passed but performance varied by year and real forecast support was not proven. Require explicit support before applying any new short negative shift.

## Limitations

Archived astronomical predictions may have arrived later than the historical forecast. A truncated monitoring snapshot cannot by itself establish an operational shortage.

## Reproduction

Keep the issue clock, source hash and earlier trial labels separate. Check the source query count as well as the numerical forecasts.

## Record history

- 2026-12-31 · Registered the three endpoint variants and criteria before scoring the actual length truncation on any of the historical starts.
- 2026-12-31 · Checked the exact legacy grid and source requests against a read-only station adapter. Recorded the pooled RMS improvement, annual reversals and missing live-clock proof.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/watershed-delta-tide-tail-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/watershed-delta-tide-tail-20261231.json)
