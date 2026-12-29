# Does a station forecast need a bounded long-term correction rather than full replacement of the predicted tide?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/salt-memory-bounds-20261229.html) · Bay-Delta water pathways · 2026-12-29 · completed

Agreement across two past windows was insufficient. Asking whether recent water was also moving away from the model helped, but the all-day correction overshot.

## Question

A point monitor along a salt front can move abruptly between water types. The hydraulic calculation has information about the change in forcing. An older point reading has little information about that change.

## Method

Compare the local lunar day estimate with the initial 25-hour modeled mean and preserve the predicted tide. Limit the background correction to the smaller disagreement at the recent and whole-week level when both signs agree. Bound its range by the observed cycle spread and instrument floor, never the measured verification error. Separately require amplitude, signed trend and neighboring prediction agreements. Compare with the identical clock and the impulse-only control.

## Measured

Use each of the original six dated launches plus September 18, with the first observed result used only after sealing every raw prediction for that launch. Do not let a later initialization train an earlier issue. Require at least 24 valid target readings per scored band and the previous support rule of 126 occupied hours in seven days and a recent reading before any adjustment. Preserve the physical model elsewhere. Measure magnitude, excluded stations, paired hold, deletion of each entire station or start and DSM2 QUAL at five and seven sites on the matching three launches. Keep first five days, week two and day 14 separate. Retain the original seven-window 5 percent station stress gate. Show unmodified control results on identical samples. No direct promotion on known data.

## Results

Across six launches the unbounded signed agreement reduced mean station RMSE from 433.93 to 416.24 µS/cm. It worsened 47 of 233 full-period station launches by over 5%. Using just the last cycle produced 67 such losses.

A spread limit alone still had 35. Requiring recent movement in the same direction reduced this to 11 with mean 420.42, but the worst increase was 71.1%.

The week's observed range and a 3% scale are sensitivity assumptions. No field calibration certificate is inferred.

## Physics

These adjustments change the observation estimate only. A concentration offset shared by two windows need not travel with incoming water.

## Prediction

The trend beat DSM2 at 20 of 21 wider comparisons, yet day 14 deteriorated to 444.57 from 434.73. That trade is unacceptable.

## Decision

Reject a lasting point correction. Shorten memory with the tidal clock and independently with local displacement.

## Limitations

Repeated development replays with historical forcing. DSM2 QUAL covers only three shared dates. Five better aligned locations and a wider set of seven are shown separately. The two additional marsh gauges carry no direct DSM2 result here. Public forecast skill remains untested.

Development test for an optional meter estimate, separate from transport. Seven earlier dates and comparisons have been examined already. The purely historical instrument forecasts use only prior readings. A prediction with a hydraulic input has later boundary information and is conditional. Reporting delay, seasonal dependence and shared sensors prevent interpreting the total as independent samples. No unmonitored location acquires skill from a successful meter.

## Reproduction

Use the study guide and pinned inputs. Preserve the case clocks, station exclusions and earlier controls. Recreate intermediate arrays in separate private scratch.

## Record history

- 2026-12-29 · Registered the method and acceptance tests before looking at its results.
- 2026-12-29 · Recorded the results and the decision. No deployed settings changed.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/salt-memory-bounds-20261229.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/salt-memory-bounds-20261229.json)
