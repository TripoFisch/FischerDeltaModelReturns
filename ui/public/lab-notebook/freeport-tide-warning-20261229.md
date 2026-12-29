# How often would an uncertainty band from the previous fortnight miss on the next one?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/freeport-tide-warning-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

A nominal 80% flow interval from recent daily differences covered only about half the later readings.

## Question

A forecast interval relying on years of archive is unavailable when a station first appears.

## Method

Use the preceding seven or fourteen days of strictly earlier 24.84 h repeat errors as proxies, or leave out the first and last week of a 28-day harmonic fit and predict the omitted week. Build limits without future observations and score width, interval penalty, wet-day coverage and each day to 14. Compare the frozen bounds over the independent periods without tuning.

## Measured

Require 80% of a full 14 days per site and ≥90% of 21-day fit readings with no gaps longer than 12 h. Show exception counts. Score raw RMSE and bias by station and start, day 14, both weeks and the full window. Compare against persistence, a 25-hour level alone and available paired solver or issued references with exact support. Require lower mean and median, no individual weekly loss over 5% against the reference and gains in both periods before follow-up. Check 15-minute clock offsets, ±3% observation scale, and the original USGS quality flags. A gauge-output win cannot establish a change to hydraulic transport.

## Results

Mean daily coverage was 50.7% with the preceding week and 53.4% with two. Mean widths were 319 and 317 m³/s. These are 100-sample or 25-hour repeats at quarter-hour resolution.

Rehearsing a missing final or initial week improved mean coverage to 72.4% or 73.8% and widened intervals to 480 or 553. Interval penalties averaged 914 and 902 compared with 976 and 959 for repeats. Smaller penalties are better.

Final-day coverage reached 74% and 80% for the two week omissions. The latter does not rescue coverage over all 14 days.

## Physics

The upper and lower errors of a nearly periodic repeat miss changes in through-flow. Predicting back into an earlier week is a sensitivity test.

## Prediction

Average coverage stayed below target. Four dates cannot calibrate probabilities across water conditions.

## Decision

Withhold calibrated error bars. Keep width, coverage and penalty together.

## Limitations

These are means of site-start root mean square errors in m³/s, with one vote per eligible pair. Discharge is signed in gauge convention. Forecast clocks were reconstructed from a later USGS archive. No matched issued competitor or network replay is available on these four dates. Seven of 52 nominal starts lacked sufficient history or targets. No separate rainfall classification was available. The dates are seasonal contrasts only.

Use exact USGS instantaneous discharge 00060 and 15-minute UTC targets. New pulls exclude 2025. The 2026 historical windows overlap earlier work. Hold the 2024 sites closed until the 2026 method is rerunnable, and avoid previously protected dates. Separate archive timestamp, actual delivery, measured point flow, depth-mean predictions and filtered boundary. Label every reconstructed driver. No change to operations or to the salinity input. Preserve gauge gaps and qualifications. The 2024 and 2026 windows are development data. The two earlier windows are independent only of this method choice. Keep missing scores out of the paired denominator. Keep the station-only method separate from a model of the physical network.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/freeport-tide-warning-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/freeport-tide-warning-20261229.json)
