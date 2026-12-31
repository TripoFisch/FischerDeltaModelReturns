# Can sparse day 14 sampling make a tidal miss look like a salt supply error?

[Sturgeon lab notebook](https://tripofisch.com/sturgeon/lab-notebook/delta-sampling-20261231.html) · Forecast verification · 2026-12-31 · completed

The sparse clock changed the apparent day one winner at ten of 29 sites or quantities. At Grant Line Canal it tripled the apparent importance of daily concentration, yet the changing part of the error still dominated.

## Question

If we observe the first forecast day only at the sparse hours used on the last day, how much does that change our diagnosis and the ranking against DSM2?

## Method

Use the archive and forecast pairs in delta-margin-20261231. Compare hours within a 24-hour lead day measured from common publication. Keep the exact recorded observation times. Require the first day to have 24 evenly spaced hourly measurements, and the last day at least two distinct matched hours on the same phase of that hourly clock. Exclude incompatible clocks without filling missing points. Keep a support audit including each reason for exclusion. If the retained sample cannot reproduce the control, do not draw a conclusion.

At each site take the day 14 hours back by thirteen days and apply this mask to the hourly day one control. Then repeat with the mask rotated by each of the 24 hourly offsets, wrapping within the same day. Do not shift either forecast relative to a measurement. Compute the fraction of squared error in daily means for the full day one, the direct mask, every rotation and the actual matched day 14. Calculate both models’ errors and which one wins with each mask.

Call a concentration-level or variation classification consistent under this screen only if the hourly first day, all 24 first-day masks and the real last day fall on the same side of half the squared error, with at least ten starts. Report separately where even the most distorted first-day example cannot reach the later level share. The first and last forecast days can have different weather, freshwater and model errors. Treat this as an aliasing test only, with no restoration of missing values and no change to the official scores.

## Measured

Full and thinned daily level shares, common starts, hour counts, root mean square error and which model is closer at each gauge.

Which observations were excluded, sampling offsets and the distribution across all 24 mask rotations.

## Results

The parent control reproduced all 420 station-day scores. Of 720 gauge starts, 575 were retained. We excluded 56 without an hourly first day, 82 with fewer than two day 14 readings and seven with an incompatible clock. Antioch conductivity had no eligible pair of days. We did not fill missing values.

Eighteen records had more than half their squared error in the daily mean throughout. Sutter Slough flow, Grant Line conductivity and Rio Vista conductivity consistently had more error in within-day variation. Eight were mixed. The closer forecast on day one changed under at least one rotation in ten of 29 records.

Grant Line Canal’s daily mean accounted for 8.7% of the first-day squared error with hourly readings. The sparse clock gave 31.3% at its original phase and 12.9% to 33.8% across rotations. The actual last day reached 43.2%. At Emmaton the 45.0% hourly share could appear anywhere from 43.7% to 57.0%.

Bacon Island stayed above 97% on both days and every mask. Dutch Slough went from 53.5% on the first day to 94.9% on the last. No rotation exceeded 71.2% there. At Holland Cut the hourly share was 23.9%, the largest masked share was 51.6% and the late value was 95.9%. For fifteen of the 29 records, the later share exceeded the entire range of the first-day mask test.

## Physics

Sparse measurements can fold changing tidal errors into the apparent daily mean. The effect cannot reproduce the full change in the errors observed at Holland Cut or Dutch Slough under the tested early conditions. This does not identify the origin of the incoming water.

## Prediction

The closer model on one day can depend on which hours were sampled. These are not independent observations of the late forecast. Three synthetic checks passed, including exact time wrapping and rejection of incomplete clocks.

## Decision

Keep all issued scores unchanged. Test water supply and travel time at Holland Cut and Dutch Slough. At Sutter, Rio Vista and Grant Line, test changing flow and conductivity against well-sampled hours. Avoid deciding on tide versus mean error at Emmaton with sparse readings.

## Limitations

The diagnostic uses archived errors after the fact. A mask test on day one can expose ambiguity but it cannot recover unmeasured day 14 tides. An hourly control is still a sample of a continuous process.

## Reproduction

Use the delta-margin-20261231 archived store and dependency paths recorded in README.md. Run sampling.py and compare all 754 rotation and control rows, the gauge support table and the 29 classifications.

## Record history

- 2026-12-31 · Recorded the comparison, prior inputs and decision criteria before evaluating outcomes.
- 2026-12-31 · Keep all issued scores unchanged. Test water supply and travel time at Holland Cut and Dutch Slough. At Sutter, Rio Vista and Grant Line, test changing flow and conductivity against well-sampled hours. Avoid deciding on tide versus mean error at Emmaton with sparse readings.

[Evidence and original files](https://tripofisch.com/sturgeon/lab-notebook/delta-sampling-20261231.html#evidence) · [Record](https://tripofisch.com/sturgeon/lab-notebook/records/delta-sampling-20261231.json)
